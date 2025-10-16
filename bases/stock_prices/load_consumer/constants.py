import os

DEBUG = os.getenv("DEBUG", "False") == "True"
CREATE_STOCK_PRICE_MAX_RETRIES = int(
    os.getenv("CREATE_STOCK_PRICE_MAX_RETRIES", "3")
)
KAFKA_CREATE_STOCK_PRICE_TOPIC = os.getenv(
    "KAFKA_CREATE_STOCK_PRICE_TOPIC",
    "create-stock-price",
)
KAFKA_CREATE_STOCK_PRICE_DLQ = os.getenv(
    "KAFKA_CREATE_STOCK_PRICE_DLQ",
    "create-stock-price-dlq",
)
KAFKA_STOCK_PRICES_CONSUMER_GROUP_ID = os.getenv(
    "KAFKA_STOCK_PRICES_CONSUMER_GROUP_ID",
    "stock-prices-consumer-group",
)
KAFKA_BOOTSTRAP_SERVERS = os.getenv(
    "KAFKA_BOOTSTRAP_SERVERS",
    "localhost:9093",
)

DATABASE_HOST = os.getenv("DATABASE_HOST", "localhost")
DATABASE_PORT = os.getenv("DATABASE_PORT", "5432")
DATABASE_NAME = os.environ["DATABASE_NAME"]
DATABASE_USER = os.environ["DATABASE_USER"]
DATABASE_PASSWORD = os.environ["DATABASE_PASSWORD"]

DATABASE_URL = (
    f"postgresql+asyncpg://{DATABASE_USER}:{DATABASE_PASSWORD}"
    f"@{DATABASE_HOST}:{DATABASE_PORT}/{DATABASE_NAME}"
)
