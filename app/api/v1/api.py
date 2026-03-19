from fastapi import APIRouter

from app.api.v1.endpoints.ai import router as ai_router
from app.api.v1.endpoints.game import router as game_router
from app.api.v1.endpoints.quiz import router as quiz_router
from app.api.v1.endpoints.user import router as user_router

api_router = APIRouter()
api_router.include_router(quiz_router)
api_router.include_router(ai_router)
api_router.include_router(game_router)
api_router.include_router(user_router)
