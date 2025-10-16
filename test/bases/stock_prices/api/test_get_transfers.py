import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from test.utils.factories.database.transfer import create_transfer


@pytest.mark.asyncio
async def test_get_transfers(
    test_client: AsyncClient,
    test_db_session: AsyncSession,
):
    # Create some transfers
    await create_transfer(session=test_db_session, symbol="AAPL", commit=True)
    await create_transfer(session=test_db_session, symbol="GOOGL", commit=True)

    # Get all transfers
    response = await test_client.get("/api/transfers/")

    assert response.status_code == 200
    assert len(response.json()) == 2
