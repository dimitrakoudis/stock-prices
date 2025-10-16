from typing import Annotated, Self

from fastapi import APIRouter, Depends, Path, Query
from fastapi_pagination import Page, Params
from pydantic import AwareDatetime, BaseModel
from starlette import status
from stock_prices.api.dependencies import (
    get_stock_price_repo,
)
from stock_prices.api.models import ErrorModel
from stock_prices.database.models import StockPrice as DBStockPrice
from stock_prices.database.repositories.stock_price_repository import (
    StockPriceRepository,
)
from stock_prices.log.core import get_logger
from stock_prices.service.models.stock_price import StockPrice

DEFAULT_PAGE = 1
DEFAULT_PAGE_SIZE = 50

logger = get_logger("api_stock_price_router")


async def get_stock_price_by_stock_price_id(
    stock_price_id: Annotated[int, Path(...)],
    stock_price_repo: Annotated[
        StockPriceRepository,
        Depends(get_stock_price_repo),
    ],
) -> DBStockPrice:
    return await stock_price_repo.find_by_id(stock_price_id)


class StockPriceOut(StockPrice):
    id: int

    @classmethod
    def from_db_stock_price(cls, db_stock_price: DBStockPrice) -> Self:
        return cls(
            id=db_stock_price.id,
            symbol=db_stock_price.symbol,
            dt=db_stock_price.dt,
            open=db_stock_price.open,
            high=db_stock_price.high,
            low=db_stock_price.low,
            close=db_stock_price.close,
            volume=db_stock_price.volume,
        )


class StockPriceIn(StockPrice):
    def to_db_stock_price(self) -> DBStockPrice:
        return DBStockPrice(
            symbol=self.symbol,
            dt=self.dt,
            open=self.open,
            high=self.high,
            low=self.low,
            close=self.close,
            volume=self.volume,
        )


class GetItemsListQueryParams(BaseModel):
    symbol: Annotated[str | None, Query(min_length=1, max_length=10)] = None
    dt__gte: Annotated[AwareDatetime | None, Query()] = None
    dt__lte: Annotated[AwareDatetime | None, Query()] = None
    page: Annotated[int, Query()] = DEFAULT_PAGE
    size: Annotated[int, Query()] = DEFAULT_PAGE_SIZE


def get_stock_price_router() -> APIRouter:
    router = APIRouter()

    @router.get("/")
    async def get_stock_price_list(
        params: Annotated[GetItemsListQueryParams, Depends()],
        stock_price_repo: Annotated[
            StockPriceRepository,
            Depends(get_stock_price_repo),
        ],
    ) -> Page[StockPriceOut]:
        common_inputs = {
            "symbol": params.symbol,
            "dt__gte": params.dt__gte,
            "dt__lte": params.dt__lte,
        }
        db_stock_prices = await stock_price_repo.find_all(
            page=params.page,
            page_size=params.size,
            **common_inputs,
        )
        db_stock_prices_count = await stock_price_repo.count(**common_inputs)
        return Page.create(
            items=[
                StockPriceOut.from_db_stock_price(db_stock_price)
                for db_stock_price in db_stock_prices
            ],
            params=Params(page=params.page, size=params.size),
            total=db_stock_prices_count,
        )

    @router.get(
        "/{stock_price_id}",
        responses={
            status.HTTP_404_NOT_FOUND: {"model": ErrorModel},
        },
    )
    async def get_stock_price_item(
        db_stock_price: Annotated[
            DBStockPrice,
            Depends(get_stock_price_by_stock_price_id),
        ],
    ) -> StockPriceOut:
        return StockPriceOut.from_db_stock_price(db_stock_price)

    @router.delete(
        "/{stock_price_id}",
        status_code=status.HTTP_204_NO_CONTENT,
        responses={
            status.HTTP_404_NOT_FOUND: {"model": ErrorModel},
        },
    )
    async def delete_stock_price_item(
        db_stock_price: Annotated[
            DBStockPrice,
            Depends(get_stock_price_by_stock_price_id),
        ],
        stock_price_repo: Annotated[
            StockPriceRepository,
            Depends(get_stock_price_repo),
        ],
    ) -> None:
        await stock_price_repo.delete(db_stock_price)
        logger.info(f"Stock price {db_stock_price.id} deleted")

    @router.post(
        "/",
        status_code=status.HTTP_201_CREATED,
        responses={
            status.HTTP_409_CONFLICT: {"model": ErrorModel},
        },
    )
    async def create_stock_price_item(
        entity: StockPriceIn,
        stock_price_repo: Annotated[
            StockPriceRepository,
            Depends(get_stock_price_repo),
        ],
    ) -> StockPriceOut:
        db_stock_price = entity.to_db_stock_price()
        await stock_price_repo.save(db_stock_price)
        logger.info("Created stock price")
        return StockPriceOut.from_db_stock_price(db_stock_price)

    @router.patch("/{stock_price_id}")
    async def update_stock_price_item(
        entity: StockPrice,
        db_stock_price: Annotated[
            DBStockPrice,
            Depends(get_stock_price_by_stock_price_id),
        ],
        stock_price_repo: Annotated[
            StockPriceRepository,
            Depends(get_stock_price_repo),
        ],
    ) -> StockPriceOut:
        db_stock_price.symbol = entity.symbol
        db_stock_price.dt = entity.dt
        db_stock_price.open = entity.open
        db_stock_price.high = entity.high
        db_stock_price.low = entity.low
        db_stock_price.close = entity.close
        db_stock_price.volume = entity.volume

        result = StockPriceOut.from_db_stock_price(db_stock_price)
        await stock_price_repo.save(db_stock_price)
        logger.info("Updated stock price")
        return result

    return router
