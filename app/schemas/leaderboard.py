from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel


class LeaderboardEntryOut(BaseModel):
    user_id: UUID
    province: str
    points: int
    winnings_amount: Decimal
    rank: int | None
