import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession


@pytest.mark.asyncio
async def test_create_transfer(
    test_client: AsyncClient,
    test_db_session: AsyncSession,
):
    # Create a transfer via POST request
    transfer_data = {
        "symbol": "AAPL",
        "interval": "1h",
    }
    response = await test_client.post("/api/transfers/", json=transfer_data)

    assert response.status_code == 201
    assert response.json()["symbol"] == "AAPL"
    assert response.json()["interval"] == "1h"
