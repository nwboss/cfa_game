from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_db
from app.schemas.question import QuestionRead, QuestionResult, QuestionSubmit
from app.services import quiz_service

router = APIRouter(prefix="/quiz", tags=["quiz"])


@router.get("/next", response_model=QuestionRead)
def get_next_quiz(
    user_id: str = Query(..., description="WeChat OpenID or internal user id"),
    subject: str | None = Query(None),
    difficulty: str | None = Query(None),
    db: Session = Depends(get_db),
):
    return quiz_service.get_next_question(
        db,
        user_id=user_id,
        subject=subject,
        difficulty=difficulty,
    )


@router.post("/submit", response_model=QuestionResult)
def submit_quiz_answer(payload: QuestionSubmit, db: Session = Depends(get_db)):
    return quiz_service.submit_answer(
        db,
        question_id=payload.question_id,
        user_id=payload.user_id,
        user_answer=payload.user_answer,
    )
