from datetime import datetime

from pydantic import BaseModel


class StockPrice(BaseModel):
    symbol: str
    dt: datetime
    open: float | None = None
    high: float | None = None
    low: float | None = None
    close: float | None = None
    volume: float | None = None
