from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)


class SessionManager:
    def __init__(self, db_url: str, echo: bool = False) -> None:
        self._engine = create_async_engine(
            db_url,
            echo=echo,
        )
        self._session_maker = async_sessionmaker(
            bind=self._engine,
            expire_on_commit=False,
            class_=AsyncSession,
        )

    def get_engine(self) -> AsyncEngine:
        return self._engine

    def is_initialized(self) -> bool:
        return self._engine is not None and self._session_maker is not None

    async def close(self) -> None:
        await self._engine.dispose()

        del self._engine
        del self._session_maker

    @asynccontextmanager
    async def session(self) -> AsyncIterator[AsyncSession]:
        async with self._session_maker() as session:
            try:
                yield session
            except Exception:
                await session.rollback()
                raise
