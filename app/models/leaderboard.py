import uuid
from datetime import date
from decimal import Decimal

from sqlalchemy import Date, Integer, Numeric, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.base_mixins import TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import LeaderboardPeriod


class LeaderboardEntry(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "leaderboard_entries"

    period_type: Mapped[LeaderboardPeriod] = mapped_column(default=LeaderboardPeriod.weekly)
    period_start: Mapped[date] = mapped_column(Date, nullable=False)
    province: Mapped[str] = mapped_column(String(80), index=True)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False, index=True)
    points: Mapped[int] = mapped_column(Integer, default=0)
    winnings_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=Decimal("0"))
    rank: Mapped[int | None] = mapped_column(Integer, nullable=True)
