from sqlalchemy import select
from stock_prices.database.models import Transfer
from stock_prices.database.repositories.base_crud_repository import (
    BaseCRUDRepository,
)


class TransferRepository(BaseCRUDRepository[Transfer]):
    async def pick_next_transfer(self) -> Transfer | None:
        """Gives the next transfer to be processed.

        Priority order:
        1. Records with processed_at = None (never processed),
            ordered by updated_at ASC
        2. Records with processed_at != None (already processed),
            ordered by processed_at ASC

        The selected record is locked with FOR UPDATE
            to prevent concurrent processing.
        """
        stmt = (
            select(Transfer)
            .order_by(
                Transfer.processed_at.is_not(
                    None
                ),  # NULL first (False < True)
                # For non-NULL, the oldest first
                Transfer.processed_at.asc().nulls_first(),
                # For NULL processed_at, oldest updated_at
                Transfer.updated_at.asc(),
            )
            .limit(1)
            .with_for_update(
                skip_locked=True
            )  # Lock the row, skip if already locked
        )

        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()
