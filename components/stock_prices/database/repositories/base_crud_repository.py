from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from stock_prices.database.base import Base


class BaseCRUDRepository[TEntity: Base]:
    _entity_class: type[TEntity]

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    def __init_subclass__(cls, **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        for base in cls.__orig_bases__:  # type: ignore[attr-defined]
            if hasattr(base, "__args__") and base.__args__:
                cls._entity_class = base.__args__[0]
                break

    async def save(self, entity: TEntity) -> None:
        self._session.add(entity)
        await self._session.flush()

    async def delete(self, entity: TEntity) -> None:
        await self._session.delete(entity)

    async def find_by_id(self, entity_id: int) -> TEntity:
        stmt = select(self._entity_class).where(
            self._entity_class.id == entity_id
        )
        return (await self._session.execute(stmt)).scalar_one()

    async def find_all(self) -> Sequence[TEntity]:
        return (
            (await self._session.execute(select(self._entity_class)))
            .scalars()
            .all()
        )
