from typing import Annotated, Self

from fastapi import APIRouter, Depends, Path
from starlette import status
from stock_prices.api.dependencies import (
    get_transfer_repo,
)
from stock_prices.api.models import ErrorModel
from stock_prices.database.models import Transfer as DBTransfer
from stock_prices.database.repositories.transfer_repository import (
    TransferRepository,
)
from stock_prices.log.core import get_logger
from stock_prices.service.models.transfer import Transfer

logger = get_logger("api_transfer_router")


async def get_transfer_by_transfer_id(
    transfer_id: Annotated[int, Path(...)],
    transfer_repo: Annotated[
        TransferRepository,
        Depends(get_transfer_repo),
    ],
) -> DBTransfer:
    return await transfer_repo.find_by_id(transfer_id)


class TransferOut(Transfer):
    id: int

    @classmethod
    def from_db_transfer(cls, db_transfer: DBTransfer) -> Self:
        return cls(
            id=db_transfer.id,
            symbol=db_transfer.symbol,
            interval=db_transfer.interval,
            pulled_until=db_transfer.pulled_until,
            processed_at=db_transfer.processed_at,
        )


class TransferIn(Transfer):
    def to_db_transfer(self) -> DBTransfer:
        return DBTransfer(
            symbol=self.symbol,
            interval=self.interval,
            pulled_until=self.pulled_until,
            processed_at=self.processed_at,
        )


def get_transfer_router() -> APIRouter:
    router = APIRouter()

    @router.get("/")
    async def get_transfer_list(
        transfer_repo: Annotated[
            TransferRepository,
            Depends(get_transfer_repo),
        ],
    ) -> list[TransferOut]:
        db_transfers = await transfer_repo.find_all()
        return [
            TransferOut.from_db_transfer(db_transfer)
            for db_transfer in db_transfers
        ]

    @router.delete(
        "/{transfer_id}",
        status_code=status.HTTP_204_NO_CONTENT,
        responses={
            status.HTTP_404_NOT_FOUND: {"model": ErrorModel},
        },
    )
    async def delete_transfer_item(
        db_transfer: Annotated[
            DBTransfer,
            Depends(get_transfer_by_transfer_id),
        ],
        transfer_repo: Annotated[
            TransferRepository,
            Depends(get_transfer_repo),
        ],
    ) -> None:
        await transfer_repo.delete(db_transfer)
        logger.info(f"Transfer {db_transfer.id} deleted")

    @router.post(
        "/",
        status_code=status.HTTP_201_CREATED,
        responses={
            status.HTTP_409_CONFLICT: {"model": ErrorModel},
        },
    )
    async def create_transfer_item(
        entity: TransferIn,
        transfer_repo: Annotated[
            TransferRepository,
            Depends(get_transfer_repo),
        ],
    ) -> TransferOut:
        db_transfer = entity.to_db_transfer()
        await transfer_repo.save(db_transfer)
        logger.info("Created transfer")
        return TransferOut.from_db_transfer(db_transfer)

    return router
