from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field


class WalletCreateIn(BaseModel):
    name: str = Field(min_length=2, max_length=60)


class WalletTopUpIn(BaseModel):
    wallet_id: UUID
    amount: Decimal = Field(gt=0)
    idempotency_key: str = Field(min_length=8, max_length=120)


class WalletOut(BaseModel):
    id: UUID
    name: str
    currency: str
    available_balance: Decimal
    is_default: bool
    status: str


class WalletTransactionOut(BaseModel):
    id: UUID
    wallet_id: UUID
    tx_type: str
    direction: str
    amount: Decimal
    status: str
    created_at: datetime
