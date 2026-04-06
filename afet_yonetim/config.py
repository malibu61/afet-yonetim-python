import os

# PostgreSQL bağlantı bilgileri
DB_CONFIG = {
    "dbname": "AfetDB",
    "user": "admin",
    "password": "password123",
    "host": "localhost",
    "port": "5432",
}

# Kafka (ThinkHazard risk listesi producer — .NET ile aynı topic)
KAFKA_BOOTSTRAP_SERVERS = os.environ.get("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
KAFKA_RISKS_TOPIC = os.environ.get("KAFKA_RISKS_TOPIC", "afet.turkey.risks")
