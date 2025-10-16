from typing import Any

from polyfactory.factories.sqlalchemy_factory import SQLAlchemyFactory
from sqlalchemy.ext.asyncio import AsyncSession
from stock_prices.database.models import Transfer


class TransferFactory(SQLAlchemyFactory[Transfer]):
    __model__ = Transfer
    __is_base_factory = True
    __set_primary_key__ = False


async def create_transfer(
    *,
    session: AsyncSession,
    flush: bool = True,
    commit: bool = False,
    **kwargs: Any,
) -> Transfer:
    item = TransferFactory.build(**kwargs)
    session.add(item)
    if flush:
        await session.flush()
    if commit:
        await session.commit()
    return item
