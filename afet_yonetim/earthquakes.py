from datetime import datetime

import psycopg2
import requests

from afet_yonetim.config import DB_CONFIG


def fetch_and_save_data():
    try:
        api_url = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_day.geojson"
        response = requests.get(api_url)
        data = response.json()

        conn = psycopg2.connect(**DB_CONFIG)    # DB_CONFIG içindeki değerlerle direkt postgrqsql bağlansıtı oluşturuyoruz.
        cur = conn.cursor()

        count = 0

        for feature in data["features"]:
            p = feature["properties"]
            c = feature["geometry"]["coordinates"]

            zaman = datetime.fromtimestamp(p["time"] / 1000.0)  # unix to datetime

            cur.execute(
                """
                INSERT INTO depremler (mag, yer, zaman, enlem, boylam, derinlik, url)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (p["mag"], p["place"], zaman, c[1], c[0], c[2], p["url"]),
            )
            count += 1

        conn.commit()
        
        print(f"{count} adet deprem verisi (son 24 saat, USGS all_day) Postgres'e kaydedildi. Debezium izlemede!")

        cur.close()
        conn.close()

    except Exception as e:
        print(f"Hata oluştu: {e}")