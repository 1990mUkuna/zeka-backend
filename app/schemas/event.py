from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class EventCreateIn(BaseModel):
    competition: str = Field(min_length=2, max_length=120)
    title: str = Field(min_length=2, max_length=255)
    starts_at: datetime


class EventOut(BaseModel):
    id: UUID
    source: str
    competition: str
    title: str
    starts_at: datetime
    status: str
