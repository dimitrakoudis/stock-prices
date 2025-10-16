from datetime import datetime

from sqlalchemy import (
    DateTime,
    Enum,
    Integer,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column
from stock_prices.database.base import Base
from stock_prices.service.models.transfer import Intervals


class Transfer(Base):
    __tablename__ = "stock_price_transfers"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    symbol: Mapped[str] = mapped_column(
        String(10), nullable=False, unique=True
    )
    interval: Mapped[Intervals] = mapped_column(
        Enum(Intervals, name="stock_price_interval"),
        default=Intervals.ONE_HOUR,
    )
    pulled_until: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        index=True,
        default=None,
    )
    processed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        index=True,
        default=None,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
