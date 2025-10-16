from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request
from stock_prices.database.repositories.stock_price_repository import (
    StockPriceRepository,
)
from stock_prices.database.repositories.transfer_repository import (
    TransferRepository,
)
from stock_prices.database.session_manager import SessionManager


async def get_db_session(request: Request) -> AsyncGenerator[AsyncSession]:
    sessionmanager: SessionManager = request.state.session_manager
    async with sessionmanager.session() as session:
        async with session.begin():
            yield session


async def get_stock_price_repo(
    db_session: Annotated[AsyncSession, Depends(get_db_session)],
) -> StockPriceRepository:
    return StockPriceRepository(db_session)


async def get_transfer_repo(
    db_session: Annotated[AsyncSession, Depends(get_db_session)],
) -> TransferRepository:
    return TransferRepository(db_session)
