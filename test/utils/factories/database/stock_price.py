from typing import Any

from polyfactory.factories.sqlalchemy_factory import SQLAlchemyFactory
from sqlalchemy.ext.asyncio import AsyncSession
from stock_prices.database.models import StockPrice


class StockPriceFactory(SQLAlchemyFactory[StockPrice]):
    __model__ = StockPrice
    __is_base_factory = True
    __set_primary_key__ = False


async def create_stock_price(
    *,
    session: AsyncSession,
    flush: bool = True,
    commit: bool = False,
    **kwargs: Any,
) -> StockPrice:
    item = StockPriceFactory.build(**kwargs)
    session.add(item)
    if flush:
        await session.flush()
    if commit:
        await session.commit()
    return item
