from enum import Enum


class WalletStatus(str, Enum):
    active = "active"
    frozen = "frozen"


class WalletTransactionType(str, Enum):
    top_up = "top_up"
    withdrawal = "withdrawal"
    stake_lock = "stake_lock"
    stake_release = "stake_release"
    payout = "payout"
    platform_fee = "platform_fee"


class TransactionDirection(str, Enum):
    credit = "credit"
    debit = "debit"


class TransactionStatus(str, Enum):
    pending = "pending"
    completed = "completed"
    failed = "failed"


class EventSource(str, Enum):
    api_football = "api_football"
    admin = "admin"


class EventStatus(str, Enum):
    scheduled = "scheduled"
    in_progress = "in_progress"
    final = "final"
    canceled = "canceled"


class BetStatus(str, Enum):
    pending = "pending"
    won = "won"
    lost = "lost"
    canceled = "canceled"


class ChallengeMode(str, Enum):
    one_vs_one = "one_vs_one"
    one_vs_group = "one_vs_group"
    group_vs_group = "group_vs_group"


class ChallengeInviteType(str, Enum):
    open_link = "open_link"
    phone_invite = "phone_invite"


class ChallengeStatus(str, Enum):
    open = "open"
    locked = "locked"
    settled = "settled"
    canceled = "canceled"


class ChallengeSide(str, Enum):
    a = "a"
    b = "b"


class LeaderboardPeriod(str, Enum):
    weekly = "weekly"
    monthly = "monthly"
    all_time = "all_time"


class GroupRole(str, Enum):
    owner = "owner"
    member = "member"
