"""ThinkHazard risk snapshot'ını Kafka topic'ine yollar."""

import json
from typing import Any, List

from afet_yonetim.config import KAFKA_BOOTSTRAP_SERVERS, KAFKA_RISKS_TOPIC


def publish_risks_snapshot(risks_payload: List[dict[str, Any]]) -> None:
   
    from confluent_kafka import KafkaException, Producer

    payload = json.dumps(risks_payload, ensure_ascii=False).encode("utf-8")
    producer = Producer({"bootstrap.servers": KAFKA_BOOTSTRAP_SERVERS})
    producer.produce(KAFKA_RISKS_TOPIC, payload)
    remaining = producer.flush(timeout=30)
    if remaining > 0:
        raise KafkaException(f"{remaining} mesaj kuyrukta kaldı (flush)")
