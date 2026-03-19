from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_db
from app.schemas.user import UserLoginRequest, UserProfileRead
from app.services import user_service

router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=list[UserProfileRead])
def list_users(db: Session = Depends(get_db)):
    return user_service.list_users(db)


@router.post("/login", response_model=UserProfileRead)
def login_user(payload: UserLoginRequest, db: Session = Depends(get_db)):
    return user_service.login(
        db,
        user_id=payload.user_id,
        display_name=payload.display_name,
    )
