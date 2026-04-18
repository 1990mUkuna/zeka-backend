import secrets
from decimal import Decimal
from urllib.parse import quote

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.bet import ChallengeBet, ChallengeParticipant
from app.models.enums import ChallengeInviteType, ChallengeMode, ChallengeSide, ChallengeStatus
from app.models.user import User
from app.models.wallet import Wallet
from app.schemas.challenge import ChallengeCreateIn, ChallengeJoinIn, ChallengeOut

router = APIRouter()


def _build_whatsapp_invite_url(invite_phone: str, token: str) -> str:
    install_link = f"https://zeka.app/install?challenge={token}"
    text = f"Join my ZEKA challenge: {install_link}"
    # WhatsApp wa.me uses international phone digits without plus sign.
    phone_digits = invite_phone.replace("+", "")
    return f"https://wa.me/{phone_digits}?text={quote(text)}"


@router.post("", response_model=ChallengeOut)
def create_challenge(
    payload: ChallengeCreateIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ChallengeOut:
    mode = ChallengeMode(payload.mode)
    invite_type = ChallengeInviteType(payload.invite_type)

    wallet = (
        db.execute(select(Wallet).where(Wallet.id == payload.wallet_id, Wallet.user_id == current_user.id))
        .scalars()
        .first()
    )
    if not wallet:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Creator wallet not found")
    if wallet.available_balance < payload.stake_amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Insufficient wallet balance for challenge stake",
        )

    challenge = ChallengeBet(
        creator_user_id=current_user.id,
        event_id=payload.event_id,
        mode=mode,
        stake_amount=payload.stake_amount,
        invite_type=invite_type,
        invite_phone=payload.invite_phone,
        invite_link_token=secrets.token_urlsafe(16),
        status=ChallengeStatus.open,
        expires_at=payload.expires_at,
    )
    db.add(challenge)
    db.flush()

    wallet.available_balance -= payload.stake_amount
    creator_participant = ChallengeParticipant(
        challenge_bet_id=challenge.id,
        user_id=current_user.id,
        wallet_id=wallet.id,
        side=ChallengeSide.a,
        stake_amount=payload.stake_amount,
        status="locked",
    )
    db.add(creator_participant)
    db.commit()
    db.refresh(challenge)

    whatsapp_invite_url = None
    if challenge.invite_type == ChallengeInviteType.phone_invite and challenge.invite_phone:
        whatsapp_invite_url = _build_whatsapp_invite_url(challenge.invite_phone, challenge.invite_link_token)

    return ChallengeOut(
        id=challenge.id,
        event_id=challenge.event_id,
        mode=challenge.mode.value,
        stake_amount=challenge.stake_amount,
        invite_type=challenge.invite_type.value,
        invite_phone=challenge.invite_phone,
        invite_link_token=challenge.invite_link_token,
        whatsapp_invite_url=whatsapp_invite_url,
        status=challenge.status.value,
        expires_at=challenge.expires_at,
    )


@router.post("/{challenge_id}/join", response_model=ChallengeOut)
def join_challenge(
    challenge_id: str,
    payload: ChallengeJoinIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ChallengeOut:
    challenge = db.get(ChallengeBet, challenge_id)
    if not challenge:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Challenge not found")

    if challenge.status != ChallengeStatus.open:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Challenge is not open")

    wallet = (
        db.execute(select(Wallet).where(Wallet.id == payload.wallet_id, Wallet.user_id == current_user.id))
        .scalars()
        .first()
    )
    if not wallet:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Wallet not found")

    if wallet.available_balance < challenge.stake_amount:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Insufficient balance")

    side = ChallengeSide(payload.side)
    side_total = (
        db.execute(
            select(func.coalesce(func.sum(ChallengeParticipant.stake_amount), Decimal("0"))).where(
                ChallengeParticipant.challenge_bet_id == challenge.id,
                ChallengeParticipant.side == side,
            )
        )
        .scalars()
        .first()
    )
    other_side = ChallengeSide.a if side == ChallengeSide.b else ChallengeSide.b
    other_side_total = (
        db.execute(
            select(func.coalesce(func.sum(ChallengeParticipant.stake_amount), Decimal("0"))).where(
                ChallengeParticipant.challenge_bet_id == challenge.id,
                ChallengeParticipant.side == other_side,
            )
        )
        .scalars()
        .first()
    )

    # Equal-stakes guard: prevent one side from exceeding the opposite side.
    if side_total + challenge.stake_amount > other_side_total + challenge.stake_amount:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Equal stake rule violation")

    wallet.available_balance -= challenge.stake_amount
    participant = ChallengeParticipant(
        challenge_bet_id=challenge.id,
        user_id=current_user.id,
        wallet_id=wallet.id,
        side=side,
        stake_amount=challenge.stake_amount,
        status="locked",
    )
    db.add(participant)
    db.commit()

    whatsapp_invite_url = None
    if challenge.invite_type == ChallengeInviteType.phone_invite and challenge.invite_phone:
        whatsapp_invite_url = _build_whatsapp_invite_url(challenge.invite_phone, challenge.invite_link_token)

    return ChallengeOut(
        id=challenge.id,
        event_id=challenge.event_id,
        mode=challenge.mode.value,
        stake_amount=challenge.stake_amount,
        invite_type=challenge.invite_type.value,
        invite_phone=challenge.invite_phone,
        invite_link_token=challenge.invite_link_token,
        whatsapp_invite_url=whatsapp_invite_url,
        status=challenge.status.value,
        expires_at=challenge.expires_at,
    )
