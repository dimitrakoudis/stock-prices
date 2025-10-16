import asyncio
from collections.abc import AsyncIterator
from datetime import UTC, datetime

import httpx
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from stock_prices.broker.core import KafkaFactory
from stock_prices.clients.yahoo_finance_client import YahooFinanceClient
from stock_prices.database.repositories.transfer_repository import (
    TransferRepository,
)
from stock_prices.database.session_manager import SessionManager
from stock_prices.log.core import get_logger
from stock_prices.pull_cron.constants import (
    DATABASE_URL,
    DEBUG,
    KAFKA_BOOTSTRAP_SERVERS,
    KAFKA_CREATE_STOCK_PRICE_TOPIC,
    PULL_CRON_INTERVAL_SECONDS,
    YAHOO_FINANCE_BASE_URL,
)
from stock_prices.service.commands import CreateEntityCommand
from stock_prices.service.models.stock_price import StockPrice

logger = get_logger("pull_cron")
kafka = KafkaFactory(bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS)
sessionmanager = SessionManager(db_url=DATABASE_URL, echo=DEBUG)


def calculate_chart_range(*, now: datetime, last_pull: datetime) -> str:
    # One of "1d","5d","1mo","3mo","6mo","1y","2y"
    delta = now - last_pull

    # Convert delta to days for easier comparison
    days = delta.total_seconds() / (24 * 3600)

    if days <= 1:
        return "1d"
    elif days <= 5:
        return "5d"
    elif days <= 30:
        return "1mo"
    elif days <= 90:
        return "3mo"
    elif days <= 180:
        return "6mo"
    elif days <= 365:
        return "1y"
    else:
        return "2y"


async def fetch_stock_prices(
    *,
    stock: str,
    interval: str,
    chart_range: str,
) -> AsyncIterator[StockPrice]:
    async with httpx.AsyncClient(
        base_url=YAHOO_FINANCE_BASE_URL,
        timeout=10,
        transport=httpx.AsyncHTTPTransport(retries=3),
    ) as yahoo_http:
        client = YahooFinanceClient(yahoo_http)
        prices = await client.get_stock_prices(
            stock=stock,
            interval=interval,
            chart_range=chart_range,
        )

        for price in prices:
            yield price


async def extract_transform_produce() -> None:
    now = datetime.now(UTC)
    async with sessionmanager.session() as session:
        transfer_repo = TransferRepository(session)
        next_transfer = await transfer_repo.pick_next_transfer()

        if not next_transfer:
            logger.info("No transfers to process")
            return

        # either the last pull or a very old datetime
        pulled_until: datetime = next_transfer.pulled_until or datetime(
            1970, 1, 1, tzinfo=UTC
        )
        if pulled_until > now:
            logger.warning(
                f"Postponing transfer with future pulled_until {next_transfer}"
            )
            return

        stock = next_transfer.symbol
        interval_value = next_transfer.interval.value
        chart_range = calculate_chart_range(now=now, last_pull=pulled_until)

        logger.info(
            f"Pulling data for: stock={stock}, "
            f"interval={interval_value}, "
            f"chart_range={chart_range}"
        )
        async for price in fetch_stock_prices(
            stock=stock,
            interval=interval_value,
            chart_range=chart_range,
        ):
            if price.dt <= pulled_until:
                logger.info(f"Skipping already pulled {price}")
                continue

            if price.dt > pulled_until:
                pulled_until = price.dt

            command = CreateEntityCommand[StockPrice](entity=price)
            message = command.model_dump(mode="json")

            async with kafka.get_producer() as producer:
                await producer.send(
                    KAFKA_CREATE_STOCK_PRICE_TOPIC,
                    value=message,
                )
            logger.info(f"[CRON SENT] {message}")

        next_transfer.processed_at = now
        next_transfer.pulled_until = pulled_until
        await session.commit()


async def run_cron() -> None:
    interval_seconds = PULL_CRON_INTERVAL_SECONDS
    logger.info(f"Starting cron job (every {interval_seconds}s)")

    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        extract_transform_produce,
        id="fetch_stock_prices",
        trigger=IntervalTrigger(seconds=interval_seconds),
    )

    scheduler.start()
    logger.info("Scheduler started")

    try:
        # Keeps the scheduler running
        await asyncio.Event().wait()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Shutting down scheduler...")
        scheduler.shutdown()
