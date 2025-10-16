import asyncio
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from stock_prices.database.repositories.transfer_repository import (
    TransferRepository,
)
from stock_prices.database.session_manager import SessionManager
from stock_prices.service.models.transfer import Intervals

from test.utils.factories.database.transfer import create_transfer


@pytest.mark.asyncio
async def test_pick_next_transfer_empty_table(
    test_db_session: AsyncSession,
) -> None:
    repository = TransferRepository(test_db_session)

    picked = await repository.pick_next_transfer()
    assert picked is None


@pytest.mark.asyncio
async def test_pick_next_transfer_priority_order(
    test_db_session: AsyncSession,
):
    now = datetime.now(timezone.utc)

    # Oldest processed transfer
    await create_transfer(
        session=test_db_session,
        symbol="AAPL",
        interval=Intervals.ONE_HOUR,
        processed_at=now - timedelta(hours=2),
        updated_at=now - timedelta(hours=2),
        commit=True,
    )

    # Recently processed transfer
    await create_transfer(
        session=test_db_session,
        symbol="GOOGL",
        interval=Intervals.ONE_HOUR,
        processed_at=now - timedelta(hours=1),
        updated_at=now - timedelta(hours=1),
        commit=True,
    )

    # Unprocessed transfer (older updated_at)
    await create_transfer(
        session=test_db_session,
        symbol="MSFT",
        interval=Intervals.ONE_HOUR,
        processed_at=None,
        updated_at=now - timedelta(hours=3),
        commit=True,
    )

    # Unprocessed transfer (newer updated_at)
    await create_transfer(
        session=test_db_session,
        symbol="TSLA",
        interval=Intervals.ONE_HOUR,
        processed_at=None,
        updated_at=now - timedelta(hours=1),
        commit=True,
    )

    repository = TransferRepository(test_db_session)

    # Act: Should pick oldest unprocessed first
    picked = await repository.pick_next_transfer()
    assert picked.symbol == "MSFT"


@pytest.mark.asyncio
async def test_pick_next_transfer_concurrent_access(
    test_sessionmanager: SessionManager,
) -> None:
    # Arrange: Create a single transfer
    async with test_sessionmanager.session() as db_session:
        await create_transfer(
            session=db_session,
            symbol="AAPL",
            interval=Intervals.ONE_HOUR,
            processed_at=None,
            commit=True,
        )

    picked_transfers = []

    async def pick_transfer_task(task_id: int) -> None:
        """Simulates a worker trying to pick a transfer."""
        async with test_sessionmanager.session() as session:
            repository = TransferRepository(session)

            # Start transaction
            picked = await repository.pick_next_transfer()

            if picked:
                picked_transfers.append((task_id, picked.symbol))
                # Simulate some processing time while holding the lock
                await asyncio.sleep(0.2)

            # Commit to release the lock
            await session.commit()

    # Act: Run multiple concurrent tasks trying to pick the same transfer
    tasks = [pick_transfer_task(i) for i in range(3)]
    await asyncio.gather(*tasks)

    # Assert: Only one task should have picked the transfer
    assert len(picked_transfers) == 1
    assert picked_transfers[0][1] == "AAPL"


@pytest.mark.asyncio
async def test_pick_next_transfer_skip_locked(
    test_sessionmanager: SessionManager,
) -> None:
    # Arrange: Create multiple transfers
    async with test_sessionmanager.session() as db_session:
        for i in range(3):
            await create_transfer(
                session=db_session,
                symbol=f"SYM{i}",
                interval=Intervals.ONE_HOUR,
                processed_at=None,
                commit=True,
            )

    picked_symbols = []
    locks_acquired = []

    async def pick_and_hold_transfer(task_id: int) -> None:
        """Pick a transfer and hold the lock for a bit."""
        async with test_sessionmanager.session() as session:
            repository = TransferRepository(session)

            picked = await repository.pick_next_transfer()

            if picked:
                locks_acquired.append(task_id)
                picked_symbols.append(picked.symbol)
                # Hold the lock
                await asyncio.sleep(0.2)

            await session.commit()

    # Act: Run concurrent tasks
    tasks = [pick_and_hold_transfer(i) for i in range(3)]
    await asyncio.gather(*tasks)

    # Assert: All tasks should have picked different transfers
    assert len(picked_symbols) == 3
    assert len(set(picked_symbols)) == 3  # All unique
    assert len(locks_acquired) == 3


@pytest.mark.asyncio
async def test_pick_next_transfer_all_locked(
    test_sessionmanager: SessionManager,
) -> None:
    async with test_sessionmanager.session() as setup_session:
        await create_transfer(
            session=setup_session,
            symbol="AAPL",
            interval=Intervals.ONE_HOUR,
            processed_at=None,
            commit=True,
        )

    result_holder = []

    async def lock_and_try_pick() -> None:
        async with test_sessionmanager.session() as session1:
            repo1 = TransferRepository(session1)

            # First pick (acquires lock)
            picked1 = await repo1.pick_next_transfer()
            assert picked1 is not None

            # Try to pick from another session while lock is held
            async with test_sessionmanager.session() as session2:
                repo2 = TransferRepository(session2)
                picked2 = await repo2.pick_next_transfer()
                result_holder.append(picked2)

            await session1.commit()

    await lock_and_try_pick()
    assert len(result_holder) == 1
    assert result_holder[0] is None
