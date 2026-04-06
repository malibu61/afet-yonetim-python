import json
import sys
from pathlib import Path

_project_root = Path(__file__).resolve().parent.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from afet_yonetim.constants.provinces import PROVINCES_GEO
from afet_yonetim.risks_kafka import publish_risks_snapshot


def log_turkey_risks_final_v3():
    hazards = ["EQ", "FL", "LS", "WF", "DR"]
    risk_prio = {"HIG": 3, "MED": 2, "LOW": 1, "VLO": 0, None: -1}

    session = requests.Session()
    retry_strategy = Retry(
        total=5,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("https://", adapter)
    session.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})

    temp_risks = {name: {} for name in PROVINCES_GEO.keys()}

    print("Veriler çekiliyor, lütfen bekleyin (Sunucu yavaş olabilir)...")

    for h in hazards:
        url = f"https://thinkhazard.org/admindiv_hazardsets/{h}.json"
        try:
            r = session.get(url, timeout=(5, 15))

            if r.status_code == 200:
                data = r.json()
                for entry in data:
                    if entry.get("level_1") == "Turkey":
                        p_name = entry.get("level_2")
                        h_lvl = entry.get("hazard_level")
                        match = next(
                            (n for n in temp_risks if n.lower() == p_name.lower()),
                            None,
                        )
                        if match:
                            temp_risks[match][h] = h_lvl
                print(f"{h} tamam.")
        except Exception:
            print(f"{h} atlandı: Sunucu cevap vermedi.")

    final_output = []
   
    for name, info in PROVINCES_GEO.items():
        final_output.append(
            {
                "id": info["id"],
                "name": name,
                "coords": [info["lat"], info["lng"]],
                "risks": temp_risks[name],
            }
        )

    print(json.dumps(final_output, ensure_ascii=False))

    try:
        publish_risks_snapshot(final_output)
        print("Kafka: risk snapshot gönderildi.")
    except Exception as e:
        print(f"Kafka'ya gönderilemedi (stdout çıktısı yine de yukarıda): {e}")


if __name__ == "__main__":
    log_turkey_risks_final_v3()