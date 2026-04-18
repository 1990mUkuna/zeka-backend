import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Numeric, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.base_mixins import TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import BetStatus, ChallengeInviteType, ChallengeMode, ChallengeSide, ChallengeStatus


class SingleBet(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "single_bets"

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    wallet_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("wallets.id", ondelete="CASCADE"))
    event_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("events.id", ondelete="CASCADE"))
    selection: Mapped[str] = mapped_column(String(120))
    stake_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    odds: Mapped[Decimal | None] = mapped_column(Numeric(10, 4), nullable=True)
    status: Mapped[BetStatus] = mapped_column(default=BetStatus.pending)
    payout_amount: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    settled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class ChallengeBet(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "challenge_bets"

    creator_user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    event_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("events.id", ondelete="CASCADE"), nullable=False
    )
    mode: Mapped[ChallengeMode] = mapped_column(nullable=False)
    stake_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    invite_type: Mapped[ChallengeInviteType] = mapped_column(default=ChallengeInviteType.open_link)
    invite_phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    invite_link_token: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    status: Mapped[ChallengeStatus] = mapped_column(default=ChallengeStatus.open)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    winner_side: Mapped[ChallengeSide | None] = mapped_column(nullable=True)
    gross_pool: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    platform_fee: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    net_payout: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    settled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class ChallengeParticipant(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "challenge_participants"

    challenge_bet_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("challenge_bets.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    wallet_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("wallets.id", ondelete="CASCADE"))
    side: Mapped[ChallengeSide] = mapped_column(nullable=False)
    stake_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="locked")
