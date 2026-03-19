from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_db
from app.schemas.ai import (
    AIExplainRequest,
    AIExplainResponse,
    AITranslateQuestionRequest,
    AITranslateQuestionResponse,
)
from app.services import ai_service

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/explain", response_model=AIExplainResponse)
def explain_question(payload: AIExplainRequest, db: Session = Depends(get_db)):
    explanation_payload = ai_service.build_explanation(
        db,
        question_id=payload.question_id,
        user_answer=payload.user_answer,
        context=payload.context,
    )
    return AIExplainResponse(**explanation_payload)


@router.post("/translate-question", response_model=AITranslateQuestionResponse)
def translate_question(payload: AITranslateQuestionRequest, db: Session = Depends(get_db)):
    translation_payload = ai_service.translate_question(
        db,
        question_id=payload.question_id,
        target_language=payload.target_language,
    )
    return AITranslateQuestionResponse(**translation_payload)
