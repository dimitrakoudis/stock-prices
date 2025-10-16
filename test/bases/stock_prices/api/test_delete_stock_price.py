import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from stock_prices.database.models import StockPrice

from test.utils.database import get_all_db_objs
from test.utils.factories.database.stock_price import create_stock_price


@pytest.mark.asyncio
async def test_delete_item_success_204(
    test_client: AsyncClient,
    test_db_session: AsyncSession,
):
    db_item = await create_stock_price(session=test_db_session, commit=True)

    assert len(await get_all_db_objs(StockPrice, test_db_session)) == 1

    response = await test_client.delete(f"/api/stock-prices/{db_item.id}")
    assert response.status_code == 204

    assert len(await get_all_db_objs(StockPrice, test_db_session)) == 0


@pytest.mark.asyncio
async def test_delete_item_error_404(
    test_client: AsyncClient,
    test_db_session: AsyncSession,
):
    assert len(await get_all_db_objs(StockPrice, test_db_session)) == 0

    response = await test_client.delete("/api/stock-prices/999")
    assert response.status_code == 404

    assert len(await get_all_db_objs(StockPrice, test_db_session)) == 0
