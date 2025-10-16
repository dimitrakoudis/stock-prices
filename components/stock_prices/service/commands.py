import uuid
from datetime import UTC, datetime

from pydantic import BaseModel, Field


class CreateEntityCommand[T](BaseModel):
    entity: T
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    dt: datetime = Field(default_factory=lambda: datetime.now(UTC))
    retries: int = 0
