from app.db.base import Base
from app.db.session import engine
from app.models import (  # noqa: F401
    ChallengeBet,
    ChallengeParticipant,
    Event,
    Group,
    GroupMember,
    LeaderboardEntry,
    OtpCode,
    SingleBet,
    User,
    Wallet,
    WalletTransaction,
)


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
