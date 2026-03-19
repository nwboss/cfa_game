from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_db
from app.schemas.game import GameDashboardResponse
from app.services import game_service

router = APIRouter(prefix="/game", tags=["game"])


@router.get("/dashboard", response_model=GameDashboardResponse)
def get_game_dashboard(
    user_id: str = Query(..., description="WeChat OpenID or internal user id"),
    db: Session = Depends(get_db),
):
    return game_service.get_dashboard(db, user_id=user_id)
