from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from functools import lru_cache
from typing import TypedDict

from fastapi import FastAPI
from sqlalchemy.exc import IntegrityError as DBIntegrityError
from sqlalchemy.exc import NoResultFound as DBNoResultFound
from stock_prices.api.error_handlers import (
    db_integrity_error_handler,
    db_no_result_found_handler,
)
from stock_prices.api.routers.get_ping_router import get_ping_router
from stock_prices.api.routers.get_stock_price_router import (
    get_stock_price_router,
)
from stock_prices.api.routers.get_transfer_router import get_transfer_router
from stock_prices.api.settings import get_settings
from stock_prices.database.session_manager import SessionManager
from stock_prices.log.core import get_logger

logger = get_logger("api")


@lru_cache()
def get_session_manager() -> SessionManager:
    settings = get_settings()
    return SessionManager(
        db_url=settings.database.url,
        echo=settings.debug,
    )


class LifespanState(TypedDict):
    session_manager: SessionManager


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[LifespanState]:
    logger.info("Service startup")
    session_manager = get_session_manager()
    yield LifespanState(
        session_manager=session_manager,
    )
    logger.info("Service shutdown - closing session manager")
    get_session_manager.cache_clear()
    if session_manager.is_initialized():
        # Close the DB connection
        await session_manager.close()


def get_app() -> FastAPI:
    app = FastAPI(
        title="Stock Prices API",
        lifespan=lifespan,
    )

    # routers
    app.include_router(get_ping_router())
    app.include_router(
        get_stock_price_router(),
        prefix="/api/stock-prices",
        tags=["stock-prices"],
    )
    app.include_router(
        get_transfer_router(),
        prefix="/api/transfers",
        tags=["transfers"],
    )

    # error handlers
    app.add_exception_handler(DBNoResultFound, db_no_result_found_handler)
    app.add_exception_handler(DBIntegrityError, db_integrity_error_handler)

    return app
