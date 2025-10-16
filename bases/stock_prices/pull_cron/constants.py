import os

DEBUG = os.getenv("DEBUG", "False") == "True"
YAHOO_FINANCE_BASE_URL = "https://query1.finance.yahoo.com/v8/finance"

KAFKA_CREATE_STOCK_PRICE_TOPIC = os.getenv(
    "KAFKA_CREATE_STOCK_PRICE_TOPIC",
    "create-stock-price",
)
KAFKA_BOOTSTRAP_SERVERS = os.getenv(
    "KAFKA_BOOTSTRAP_SERVERS",
    "localhost:9093",
)
PULL_CRON_INTERVAL_SECONDS = int(os.getenv("PULL_CRON_INTERVAL_SECONDS", "60"))

DATABASE_HOST = os.getenv("DATABASE_HOST", "localhost")
DATABASE_PORT = os.getenv("DATABASE_PORT", "5432")
DATABASE_NAME = os.environ["DATABASE_NAME"]
DATABASE_USER = os.environ["DATABASE_USER"]
DATABASE_PASSWORD = os.environ["DATABASE_PASSWORD"]

DATABASE_URL = (
    f"postgresql+asyncpg://{DATABASE_USER}:{DATABASE_PASSWORD}"
    f"@{DATABASE_HOST}:{DATABASE_PORT}/{DATABASE_NAME}"
)
