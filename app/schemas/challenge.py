from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field


class ChallengeCreateIn(BaseModel):
    event_id: UUID
    wallet_id: UUID
    mode: str
    stake_amount: Decimal = Field(gt=0)
    invite_type: str
    invite_phone: str | None = None
    expires_at: datetime


class ChallengeJoinIn(BaseModel):
    wallet_id: UUID
    side: str


class ChallengeOut(BaseModel):
    id: UUID
    event_id: UUID
    mode: str
    stake_amount: Decimal
    invite_type: str
    invite_phone: str | None
    invite_link_token: str
    whatsapp_invite_url: str | None = None
    status: str
    expires_at: datetime
