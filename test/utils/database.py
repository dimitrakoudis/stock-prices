from collections.abc import Sequence
from typing import TypeVar

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

T = TypeVar("T")


async def get_all_db_objs(
    model: type[T],
    db_session: AsyncSession,
) -> Sequence[T]:
    qry = select(model)
    return (await db_session.execute(qry)).scalars().all()
