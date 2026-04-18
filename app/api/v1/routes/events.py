from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.enums import EventSource, EventStatus
from app.models.event import Event
from app.schemas.event import EventCreateIn, EventOut

router = APIRouter()


@router.get("", response_model=list[EventOut])
def list_events(db: Session = Depends(get_db)) -> list[EventOut]:
    events = db.execute(select(Event).order_by(Event.starts_at.asc())).scalars().all()
    return [
        EventOut(
            id=e.id,
            source=e.source.value,
            competition=e.competition,
            title=e.title,
            starts_at=e.starts_at,
            status=e.status.value,
        )
        for e in events
    ]


@router.post("/admin/local", response_model=EventOut)
def create_local_event(payload: EventCreateIn, db: Session = Depends(get_db)) -> EventOut:
    event = Event(
        source=EventSource.admin,
        competition=payload.competition,
        title=payload.title,
        starts_at=payload.starts_at,
        status=EventStatus.scheduled,
    )
    db.add(event)
    db.commit()
    db.refresh(event)

    return EventOut(
        id=event.id,
        source=event.source.value,
        competition=event.competition,
        title=event.title,
        starts_at=event.starts_at,
        status=event.status.value,
    )
