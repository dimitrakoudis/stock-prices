from collections.abc import AsyncIterator
from pathlib import Path

import pytest_asyncio
from asgi_lifespan import LifespanManager
from dotenv import load_dotenv
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from starlette.types import ASGIApp
from stock_prices.api.core import get_app
from stock_prices.api.settings import get_settings
from stock_prices.database.base import Base
from stock_prices.database.session_manager import SessionManager


def pytest_configure(config):
    """IMPORTANT: this hook will replace env variables for testing."""
    load_dotenv(Path(__file__).parent / "test.env")


@pytest_asyncio.fixture
def test_app() -> FastAPI:
    return get_app()


@pytest_asyncio.fixture
async def asgi_app(test_app: FastAPI) -> AsyncIterator[ASGIApp]:
    async with LifespanManager(test_app) as manager:
        yield manager.app


@pytest_asyncio.fixture
async def test_client(asgi_app: ASGIApp) -> AsyncIterator[AsyncClient]:
    async with AsyncClient(
        transport=ASGITransport(
            app=asgi_app,  # type: ignore
            raise_app_exceptions=False,
        ),
        base_url="http://test",
    ) as client:
        yield client


@pytest_asyncio.fixture(scope="session", loop_scope="session")
async def create_db_if_not_exists():
    db_settings = get_settings().database
    db_name = db_settings.name
    db_port = db_settings.port
    postgres_url = db_settings.url.replace(
        f"{db_port}/{db_name}", f"{db_port}/postgres"
    )
    system_engine = create_async_engine(postgres_url)

    async with system_engine.connect() as conn:
        result = await conn.execute(  # Added await here
            text("SELECT 1 FROM pg_database WHERE datname = :database"),
            {"database": db_name},
        )
        exists = result.scalar() is not None
        await conn.commit()

        if not exists:
            conn2 = await conn.execution_options(isolation_level="AUTOCOMMIT")
            try:
                await conn2.execute(text(f'CREATE DATABASE "{db_name}"'))
            finally:
                await conn2.close()

    await system_engine.dispose()

    return None


@pytest_asyncio.fixture
async def test_sessionmanager(
    create_db_if_not_exists,
) -> AsyncIterator[SessionManager]:
    # Instantiate a sessionmanager using test settings and
    # create all tables and indices using current sql models.
    settings = get_settings()
    session_manager = SessionManager(
        db_url=settings.database.url,
        echo=settings.debug,
    )

    async with session_manager.get_engine().begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS hstore;"))
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    yield session_manager

    if session_manager.is_initialized():
        async with session_manager.get_engine().begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
        await session_manager.close()


@pytest_asyncio.fixture
async def test_db_session(test_sessionmanager) -> AsyncIterator[AsyncSession]:
    async with test_sessionmanager.session() as session:
        yield session
