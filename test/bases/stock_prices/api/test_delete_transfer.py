import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from test.utils.factories.database.transfer import create_transfer


@pytest.mark.asyncio
async def test_delete_transfer(
    test_client: AsyncClient,
    test_db_session: AsyncSession,
):
    # Create a transfer first
    transfer = await create_transfer(
        session=test_db_session,
        symbol="AAPL",
        commit=True,
    )

    # Delete via DELETE request
    response = await test_client.delete(f"/api/transfers/{transfer.id}")

    assert response.status_code == 204
