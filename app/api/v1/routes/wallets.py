from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.enums import TransactionDirection, TransactionStatus, WalletStatus, WalletTransactionType
from app.models.user import User
from app.models.wallet import Wallet, WalletTransaction
from app.schemas.wallet import WalletCreateIn, WalletOut, WalletTopUpIn, WalletTransactionOut

router = APIRouter()


@router.post("", response_model=WalletOut)
def create_wallet(
    payload: WalletCreateIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> WalletOut:
    user_wallet_count = (
        db.execute(select(Wallet).where(Wallet.user_id == current_user.id)).scalars().all()
    )
    wallet = Wallet(
        user_id=current_user.id,
        name=payload.name,
        currency="CDF",
        is_default=len(user_wallet_count) == 0,
        status=WalletStatus.active,
    )
    db.add(wallet)
    db.commit()
    db.refresh(wallet)

    return WalletOut(
        id=wallet.id,
        name=wallet.name,
        currency=wallet.currency,
        available_balance=wallet.available_balance,
        is_default=wallet.is_default,
        status=wallet.status.value,
    )


@router.get("", response_model=list[WalletOut])
def list_wallets(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[WalletOut]:
    wallets = db.execute(select(Wallet).where(Wallet.user_id == current_user.id)).scalars().all()
    return [
        WalletOut(
            id=w.id,
            name=w.name,
            currency=w.currency,
            available_balance=w.available_balance,
            is_default=w.is_default,
            status=w.status.value,
        )
        for w in wallets
    ]


@router.post("/top-up", response_model=WalletTransactionOut)
def top_up_wallet(
    payload: WalletTopUpIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> WalletTransactionOut:
    existing_tx = (
        db.execute(select(WalletTransaction).where(WalletTransaction.idempotency_key == payload.idempotency_key))
        .scalars()
        .first()
    )
    if existing_tx:
        return WalletTransactionOut(
            id=existing_tx.id,
            wallet_id=existing_tx.wallet_id,
            tx_type=existing_tx.tx_type.value,
            direction=existing_tx.direction.value,
            amount=existing_tx.amount,
            status=existing_tx.status.value,
            created_at=existing_tx.created_at,
        )

    wallet = (
        db.execute(select(Wallet).where(Wallet.id == payload.wallet_id, Wallet.user_id == current_user.id))
        .scalars()
        .first()
    )
    if not wallet:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Wallet not found")

    wallet.available_balance += Decimal(payload.amount)
    tx = WalletTransaction(
        wallet_id=wallet.id,
        tx_type=WalletTransactionType.top_up,
        direction=TransactionDirection.credit,
        amount=payload.amount,
        status=TransactionStatus.completed,
        reference_type="manual_top_up",
        idempotency_key=payload.idempotency_key,
    )

    db.add(tx)
    db.commit()
    db.refresh(tx)

    return WalletTransactionOut(
        id=tx.id,
        wallet_id=tx.wallet_id,
        tx_type=tx.tx_type.value,
        direction=tx.direction.value,
        amount=tx.amount,
        status=tx.status.value,
        created_at=tx.created_at,
    )


@router.get("/{wallet_id}/transactions", response_model=list[WalletTransactionOut])
def wallet_transactions(
    wallet_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[WalletTransactionOut]:
    wallet = (
        db.execute(select(Wallet).where(Wallet.id == wallet_id, Wallet.user_id == current_user.id)).scalars().first()
    )
    if not wallet:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Wallet not found")

    txs = (
        db.execute(select(WalletTransaction).where(WalletTransaction.wallet_id == wallet.id))
        .scalars()
        .all()
    )
    return [
        WalletTransactionOut(
            id=t.id,
            wallet_id=t.wallet_id,
            tx_type=t.tx_type.value,
            direction=t.direction.value,
            amount=t.amount,
            status=t.status.value,
            created_at=t.created_at,
        )
        for t in txs
    ]
