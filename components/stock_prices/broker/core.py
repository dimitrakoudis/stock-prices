import json
from contextlib import asynccontextmanager
from json import JSONDecodeError
from typing import AsyncIterator

from aiokafka import AIOKafkaConsumer, AIOKafkaProducer, ConsumerRecord
from stock_prices.log.core import get_logger

logger = get_logger(__name__)


def parse_kafka_message(message: ConsumerRecord) -> dict:
    message_value = message.value
    if isinstance(message_value, dict):
        return message_value

    if isinstance(message_value, bytes):
        message_value = message_value.decode("utf-8")

    try:
        return json.loads(message_value)
    except JSONDecodeError:
        logger.exception("Failed to parse message")
        return {"message": message_value}


class KafkaFactory:
    def __init__(self, bootstrap_servers: str):
        self._bootstrap_servers = bootstrap_servers

    @asynccontextmanager
    async def get_consumer(
        self, *, topic: str, group_id: str
    ) -> AsyncIterator[AIOKafkaConsumer]:
        consumer = AIOKafkaConsumer(
            topic,
            bootstrap_servers=self._bootstrap_servers,
            group_id=group_id,
            auto_offset_reset="latest",
            enable_auto_commit=True,
            # value_deserializer=lambda x: json.loads(x.decode("utf-8")),
        )

        await consumer.start()
        try:
            yield consumer
        finally:
            await consumer.stop()

    @asynccontextmanager
    async def get_producer(self) -> AsyncIterator[AIOKafkaProducer]:
        producer = AIOKafkaProducer(
            bootstrap_servers=self._bootstrap_servers,
            value_serializer=lambda x: json.dumps(x).encode("utf-8"),
        )

        await producer.start()
        try:
            yield producer
        finally:
            await producer.stop()
