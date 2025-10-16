from datetime import datetime

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from stock_prices.database.models import StockPrice

from test.utils.database import get_all_db_objs
from test.utils.factories.database.stock_price import (
    create_stock_price,
)

create_item_request = {
    "symbol": "AAPL",
    "dt": "2025-10-16T00:00:00Z",
    "open": 100.0,
    "high": 101.0,
    "low": 99.0,
    "close": 100.5,
    "volume": 1000,
}


@pytest.mark.asyncio
async def test_create_item_success_201(
    test_client: AsyncClient,
    test_db_session: AsyncSession,
):
    assert len(await get_all_db_objs(StockPrice, test_db_session)) == 0

    response = await test_client.post(
        "/api/stock-prices/",
        json=create_item_request,
    )
    assert response.status_code == 201

    assert len(await get_all_db_objs(StockPrice, test_db_session)) == 1


@pytest.mark.asyncio
async def test_create_item_error_409(
    test_client: AsyncClient,
    test_db_session: AsyncSession,
):
    await create_stock_price(
        session=test_db_session,
        commit=True,
        symbol=create_item_request["symbol"],
        dt=datetime.fromisoformat(create_item_request["dt"]),
    )

    assert len(await get_all_db_objs(StockPrice, test_db_session)) == 1

    response = await test_client.post(
        "/api/stock-prices/",
        json=create_item_request,
    )
    assert response.status_code == 409
    assert len(await get_all_db_objs(StockPrice, test_db_session)) == 1
