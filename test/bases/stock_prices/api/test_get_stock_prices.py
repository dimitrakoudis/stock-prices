from datetime import UTC, datetime

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from stock_prices.database.models import StockPrice

from test.utils.database import get_all_db_objs
from test.utils.factories.database.stock_price import (
    create_stock_price,
)


@pytest.mark.asyncio
async def test_get_all_items_success_200_empty(
    test_client: AsyncClient,
    test_db_session: AsyncSession,
):
    assert len(await get_all_db_objs(StockPrice, test_db_session)) == 0

    response = await test_client.get(
        "/api/stock-prices/",
    )
    assert response.status_code == 200

    data = response.json()
    assert data["total"] == 0
    assert data["items"] == []
    assert data["page"] == 1
    assert data["size"] == 50


@pytest.mark.asyncio
async def test_get_all_items_success_200_with_data(
    test_client: AsyncClient,
    test_db_session: AsyncSession,
):
    await create_stock_price(
        session=test_db_session,
        symbol="AAPL",
        dt=datetime(2025, 10, 15),
        commit=True,
    )
    await create_stock_price(
        session=test_db_session,
        symbol="AAPL",
        dt=datetime(2025, 10, 16),
        commit=True,
    )

    assert len(await get_all_db_objs(StockPrice, test_db_session)) == 2

    response = await test_client.get(
        "/api/stock-prices/",
    )
    assert response.status_code == 200

    data = response.json()
    assert data["total"] == 2
    assert len(data["items"]) == 2
    assert data["page"] == 1
    assert data["size"] == 50


@pytest.mark.asyncio
async def test_get_all_items_with_symbol_filter(
    test_client: AsyncClient,
    test_db_session: AsyncSession,
):
    await create_stock_price(
        session=test_db_session,
        symbol="AAPL",
        dt=datetime(2025, 10, 15),
        commit=True,
    )
    await create_stock_price(
        session=test_db_session,
        symbol="GOOGL",
        dt=datetime(2025, 10, 16),
        commit=True,
    )

    response = await test_client.get(
        "/api/stock-prices/?symbol=AAPL",
    )
    assert response.status_code == 200

    data = response.json()
    assert data["total"] == 1
    assert len(data["items"]) == 1
    assert data["items"][0]["symbol"] == "AAPL"


@pytest.mark.asyncio
async def test_get_all_items_with_pagination(
    test_client: AsyncClient,
    test_db_session: AsyncSession,
):
    for i in range(5):
        await create_stock_price(
            session=test_db_session,
            symbol="AAPL",
            dt=datetime(2025, 10, 10 + i),
            commit=True,
        )

    assert len(await get_all_db_objs(StockPrice, test_db_session)) == 5

    response = await test_client.get(
        "/api/stock-prices/?page=1&size=2",
    )
    assert response.status_code == 200

    data = response.json()
    assert data["total"] == 5
    assert len(data["items"]) == 2
    assert data["page"] == 1
    assert data["size"] == 2


@pytest.mark.asyncio
async def test_get_all_items_with_dt_filters(
    test_client: AsyncClient,
    test_db_session: AsyncSession,
):
    await create_stock_price(
        session=test_db_session,
        dt=datetime(2025, 10, 15, 10, tzinfo=UTC),
        commit=True,
    )
    await create_stock_price(
        session=test_db_session,
        dt=datetime(2025, 10, 15, 11, tzinfo=UTC),
        commit=True,
    )
    await create_stock_price(
        session=test_db_session,
        dt=datetime(2025, 10, 15, 12, tzinfo=UTC),
        commit=True,
    )
    await create_stock_price(
        session=test_db_session,
        dt=datetime(2025, 10, 15, 13, tzinfo=UTC),
        commit=True,
    )

    response = await test_client.get(
        "/api/stock-prices/?"
        "dt__gte=2025-10-15T10:30:00Z&dt__lte=2025-10-15T12:30:00Z",
    )
    assert response.status_code == 200

    data = response.json()
    assert data["total"] == 2
    assert len(data["items"]) == 2
    assert datetime.fromisoformat(data["items"][0]["dt"]) == datetime(
        2025, 10, 15, 12, tzinfo=UTC
    )
    assert datetime.fromisoformat(data["items"][1]["dt"]) == datetime(
        2025, 10, 15, 11, tzinfo=UTC
    )
