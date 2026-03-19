from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Question, UserProgress


class CRUDQuestion:
    def get_next_unfinished(
        self,
        db: Session,
        user_id: str,
        subject: str | None = None,
        difficulty: str | None = None,
    ) -> Question | None:
        answered_subquery = (
            select(UserProgress.question_id).where(UserProgress.user_id == user_id)
        )

        query = db.query(Question).filter(~Question.id.in_(answered_subquery))

        if subject:
            query = query.filter(Question.subject == subject)
        if difficulty:
            query = query.filter(Question.difficulty == difficulty)

        return query.order_by(Question.id.asc()).first()

    def get_by_id(self, db: Session, question_id: int) -> Question | None:
        return db.query(Question).filter(Question.id == question_id).first()


question_crud = CRUDQuestion()
