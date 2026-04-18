from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class UserMeOut(BaseModel):
    id: UUID
    phone: str
    full_name: str | None
    username: str | None
    province: str | None
    phone_verified_at: datetime | None


class UserProfileUpdateIn(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    username: str = Field(min_length=3, max_length=50)
    province: str = Field(min_length=2, max_length=80)
