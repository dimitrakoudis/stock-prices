from aiokafka import ConsumerRecord
from pydantic import TypeAdapter
from sqlalchemy.exc import IntegrityError
from stock_prices.broker.core import KafkaFactory, parse_kafka_message
from stock_prices.database.models.stock_price import StockPrice as DBStockPrice
from stock_prices.database.repositories.stock_price_repository import (
    StockPriceRepository,
)
from stock_prices.database.session_manager import SessionManager
from stock_prices.load_consumer.constants import (
    CREATE_STOCK_PRICE_MAX_RETRIES,
    DATABASE_URL,
    DEBUG,
    KAFKA_BOOTSTRAP_SERVERS,
    KAFKA_CREATE_STOCK_PRICE_DLQ,
    KAFKA_CREATE_STOCK_PRICE_TOPIC,
    KAFKA_STOCK_PRICES_CONSUMER_GROUP_ID,
)
from stock_prices.log.core import get_logger
from stock_prices.service.commands import CreateEntityCommand
from stock_prices.service.models.stock_price import StockPrice

logger = get_logger("load_consumer")

kafka = KafkaFactory(bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS)
sessionmanager = SessionManager(db_url=DATABASE_URL, echo=DEBUG)


async def produce_message(message: dict, topic: str, **kwargs) -> None:
    async with kafka.get_producer() as producer:
        await producer.send(topic, value=message, **kwargs)


async def create_stock_price(stock_price: StockPrice) -> None:
    async with sessionmanager.session() as session:
        async with session.begin():
            stock_price_repo = StockPriceRepository(session)
            db_stock_price = DBStockPrice(
                symbol=stock_price.symbol,
                dt=stock_price.dt,
                open=stock_price.open,
                high=stock_price.high,
                low=stock_price.low,
                close=stock_price.close,
                volume=stock_price.volume,
            )
            await stock_price_repo.save(db_stock_price)
            logger.info(f"Created stock price {stock_price}")


async def handle_message(message: ConsumerRecord) -> None:
    message_value = parse_kafka_message(message)
    ta = TypeAdapter(CreateEntityCommand[StockPrice])

    try:
        command = ta.validate_python(message_value)
    except Exception as e:
        await produce_message(
            message_value,
            KAFKA_CREATE_STOCK_PRICE_DLQ,
            headers=[
                ("reason", b"Failed to parse message"),
                ("error", str(e).encode("utf-8")),
            ],
        )
        logger.exception("Moved to DLQ because failed to parse message")
        return None

    try:
        await create_stock_price(command.entity)
    except IntegrityError:
        logger.info("Passing error of duplicate creation attempt")
    except Exception as e:
        error_value = str(e).encode("utf-8")
        if command.retries >= CREATE_STOCK_PRICE_MAX_RETRIES:
            logger.error("Moving failed message to DLQ")
            await produce_message(
                command.model_dump(mode="json"),
                KAFKA_CREATE_STOCK_PRICE_DLQ,
                headers=[
                    ("reason", b"Exceeded retries"),
                    ("error", error_value),
                ],
            )
        else:
            logger.error("Retrying failed message")
            command.retries += 1
            await produce_message(
                command.model_dump(mode="json"),
                KAFKA_CREATE_STOCK_PRICE_TOPIC,
                headers=[
                    ("reason", b"Failed to create entity"),
                    ("error", error_value),
                ],
            )


async def run_consumer() -> None:
    logger.info(f"Started consuming topic: {KAFKA_CREATE_STOCK_PRICE_TOPIC}")

    async with kafka.get_consumer(
        topic=KAFKA_CREATE_STOCK_PRICE_TOPIC,
        group_id=KAFKA_STOCK_PRICES_CONSUMER_GROUP_ID,
    ) as consumer:
        async for message in consumer:
            await handle_message(message)
