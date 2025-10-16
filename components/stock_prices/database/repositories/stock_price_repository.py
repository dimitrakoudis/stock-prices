from collections.abc import Sequence
from datetime import datetime
from typing import Any

from pydantic import AwareDatetime
from sqlalchemy import ColumnElement, and_, func, select
from stock_prices.database.models import StockPrice
from stock_prices.database.repositories.base_crud_repository import (
    BaseCRUDRepository,
)

MAX_PAGE_SIZE = 100  # this is also the max size of fastapi_pagination


def _get_where_clauses(
    *,
    symbol: str | None = None,
    dt__gte: AwareDatetime | None = None,
    dt__lte: AwareDatetime | None = None,
    **_: Any,
) -> list[ColumnElement[bool]]:
    where_clauses = []
    if symbol:
        where_clauses.append(StockPrice.symbol == symbol)
    if dt__gte:
        where_clauses.append(StockPrice.dt >= dt__gte)
    if dt__lte:
        where_clauses.append(StockPrice.dt <= dt__lte)
    return where_clauses


class StockPriceRepository(BaseCRUDRepository[StockPrice]):
    async def find_all(
        self,
        *,
        symbol: str | None = None,
        dt__gte: datetime | None = None,
        dt__lte: datetime | None = None,
        page: int = 1,
        page_size: int = MAX_PAGE_SIZE,
    ) -> Sequence[StockPrice]:
        stmt = (
            select(StockPrice)
            .where(and_(True, *_get_where_clauses(**locals())))
            .order_by(StockPrice.dt.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        return (await self._session.execute(stmt)).scalars().all()

    async def count(
        self,
        *,
        symbol: str | None = None,
        dt__gte: datetime | None = None,
        dt__lte: datetime | None = None,
    ) -> int:
        stmt = select(func.count(StockPrice.id)).where(
            and_(True, *_get_where_clauses(**locals()))
        )
        return (await self._session.execute(stmt)).scalar_one()
