import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from stock_prices.database.models import StockPrice

from test.utils.database import get_all_db_objs
from test.utils.factories.database.stock_price import create_stock_price

update_item_request = {
    "symbol": "GOOGL",
    "dt": "2025-10-17T00:00:00Z",
    "open": 200.0,
    "high": 202.0,
    "low": 199.0,
    "close": 201.5,
    "volume": 2000,
}


@pytest.mark.asyncio
async def test_update_item_success_200(
    test_client: AsyncClient,
    test_db_session: AsyncSession,
):
    db_item = await create_stock_price(
        session=test_db_session,
        commit=True,
    )

    assert len(await get_all_db_objs(StockPrice, test_db_session)) == 1

    response = await test_client.patch(
        f"/api/stock-prices/{db_item.id}",
        json=update_item_request,
    )
    assert response.status_code == 200

    data = response.json()
    assert data["id"] == db_item.id
    assert data["symbol"] == "GOOGL"
    assert data["dt"] == "2025-10-17T00:00:00Z"
    assert data["open"] == 200.0
    assert data["high"] == 202.0
    assert data["low"] == 199.0
    assert data["close"] == 201.5
    assert data["volume"] == 2000

    assert len(await get_all_db_objs(StockPrice, test_db_session)) == 1


@pytest.mark.asyncio
async def test_update_item_error_404(
    test_client: AsyncClient,
    test_db_session: AsyncSession,
):
    assert len(await get_all_db_objs(StockPrice, test_db_session)) == 0

    response = await test_client.patch(
        "/api/stock-prices/999",
        json=update_item_request,
    )
    assert response.status_code == 404

    assert len(await get_all_db_objs(StockPrice, test_db_session)) == 0
