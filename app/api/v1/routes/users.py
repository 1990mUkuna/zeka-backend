from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.user import UserMeOut, UserProfileUpdateIn

router = APIRouter()


@router.get("/me", response_model=UserMeOut)
def me(current_user: User = Depends(get_current_user)) -> UserMeOut:
    return UserMeOut(
        id=current_user.id,
        phone=current_user.phone,
        full_name=current_user.full_name,
        username=current_user.username,
        province=current_user.province,
        phone_verified_at=current_user.phone_verified_at,
    )


@router.patch("/me/profile", response_model=UserMeOut)
def update_profile(
    payload: UserProfileUpdateIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> UserMeOut:
    existing = db.execute(select(User).where(User.username == payload.username)).scalars().first()
    if existing and existing.id != current_user.id:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username is already taken")

    current_user.full_name = payload.full_name
    current_user.username = payload.username.lower().strip()
    current_user.province = payload.province
    db.commit()
    db.refresh(current_user)

    return UserMeOut(
        id=current_user.id,
        phone=current_user.phone,
        full_name=current_user.full_name,
        username=current_user.username,
        province=current_user.province,
        phone_verified_at=current_user.phone_verified_at,
    )
