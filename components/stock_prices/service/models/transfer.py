from datetime import datetime
from enum import Enum

from pydantic import BaseModel


class Intervals(str, Enum):
    ONE_HOUR = "1h"


class Transfer(BaseModel):
    symbol: str
    interval: Intervals
    pulled_until: datetime | None = None
    processed_at: datetime | None = None
