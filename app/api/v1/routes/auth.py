import hashlib
import random
from datetime import UTC, datetime, timedelta

import phonenumbers
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import create_access_token
from app.db.session import get_db
from app.models.user import OtpCode, User
from app.schemas.auth import OtpRequestIn, OtpVerifyIn, TokenOut

router = APIRouter()


def _normalize_phone(phone: str) -> str:
    try:
        parsed = phonenumbers.parse(phone, None)
        if not phonenumbers.is_valid_number(parsed):
            raise ValueError("Invalid phone")
        return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
    except phonenumbers.NumberParseException as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid phone format") from exc


def _hash_otp(phone: str, code: str) -> str:
    material = f"{phone}:{code}:{settings.jwt_secret_key}".encode("utf-8")
    return hashlib.sha256(material).hexdigest()


@router.post("/otp/request")
def request_otp(payload: OtpRequestIn, db: Session = Depends(get_db)) -> dict[str, str]:
    phone = _normalize_phone(payload.phone)
    code = str(random.randint(1000, 9999))
    expires_at = datetime.now(UTC) + timedelta(minutes=settings.otp_expire_minutes)

    otp = OtpCode(
        phone=phone,
        code_hash=_hash_otp(phone, code),
        purpose="login",
        expires_at=expires_at,
        created_at=datetime.now(UTC),
    )
    db.add(otp)
    db.commit()

    # For local dev only: return code directly so frontend/testing can continue quickly.
    return {"message": "OTP generated", "phone": phone, "dev_code": code}


@router.post("/otp/verify", response_model=TokenOut)
def verify_otp(payload: OtpVerifyIn, db: Session = Depends(get_db)) -> TokenOut:
    phone = _normalize_phone(payload.phone)

    stmt = (
        select(OtpCode)
        .where(OtpCode.phone == phone)
        .where(OtpCode.consumed_at.is_(None))
        .order_by(OtpCode.created_at.desc())
    )
    otp = db.execute(stmt).scalars().first()
    if not otp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="OTP not found")

    if otp.expires_at < datetime.now(UTC):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="OTP expired")

    if _hash_otp(phone, payload.code) != otp.code_hash:
        otp.attempts += 1
        db.commit()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid OTP")

    user = db.execute(select(User).where(User.phone == phone)).scalars().first()
    if not user:
        user = User(phone=phone, phone_verified_at=datetime.now(UTC))
        db.add(user)
        db.flush()

    otp.user_id = user.id
    otp.consumed_at = datetime.now(UTC)
    user.phone_verified_at = datetime.now(UTC)
    db.commit()

    token = create_access_token(str(user.id))
    return TokenOut(access_token=token)
