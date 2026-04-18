import uuid
from decimal import Decimal

from sqlalchemy import ForeignKey, Numeric, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base_mixins import TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import (
    TransactionDirection,
    TransactionStatus,
    WalletStatus,
    WalletTransactionType,
)


class Wallet(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "wallets"

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(60), default="Main Wallet")
    currency: Mapped[str] = mapped_column(String(3), default="CDF")
    available_balance: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=Decimal("0"))
    is_default: Mapped[bool] = mapped_column(default=False)
    status: Mapped[WalletStatus] = mapped_column(default=WalletStatus.active)

    user = relationship("User", back_populates="wallets")
    transactions = relationship("WalletTransaction", back_populates="wallet")


class WalletTransaction(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "wallet_transactions"

    wallet_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("wallets.id", ondelete="CASCADE"))
    tx_type: Mapped[WalletTransactionType] = mapped_column(nullable=False)
    direction: Mapped[TransactionDirection] = mapped_column(nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    status: Mapped[TransactionStatus] = mapped_column(default=TransactionStatus.completed)
    reference_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    reference_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    idempotency_key: Mapped[str] = mapped_column(String(120), unique=True, index=True)

    wallet = relationship("Wallet", back_populates="transactions")
