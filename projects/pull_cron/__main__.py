import asyncio
from pathlib import Path

from dotenv import load_dotenv

if __name__ == "__main__":
    load_dotenv(Path(__file__).parent / ".env")

    # important to load env before importing any other modules
    from stock_prices.pull_cron.core import run_cron

    asyncio.run(run_cron())
