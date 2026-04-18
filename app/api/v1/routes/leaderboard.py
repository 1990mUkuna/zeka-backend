from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.leaderboard import LeaderboardEntry
from app.schemas.leaderboard import LeaderboardEntryOut

router = APIRouter()


@router.get("/province/{province}", response_model=list[LeaderboardEntryOut])
def province_leaderboard(province: str, db: Session = Depends(get_db)) -> list[LeaderboardEntryOut]:
    entries = (
        db.execute(
            select(LeaderboardEntry)
            .where(LeaderboardEntry.province == province)
            .order_by(LeaderboardEntry.rank.asc().nulls_last(), LeaderboardEntry.points.desc())
        )
        .scalars()
        .all()
    )

    return [
        LeaderboardEntryOut(
            user_id=e.user_id,
            province=e.province,
            points=e.points,
            winnings_amount=e.winnings_amount,
            rank=e.rank,
        )
        for e in entries
    ]
