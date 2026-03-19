from sqlalchemy.orm import Session

from app.models import Question, UserProgress


class CRUDUserProgress:
    def create(
        self,
        db: Session,
        *,
        user_id: str,
        question_id: int,
        user_answer: str,
        is_correct: bool,
    ) -> UserProgress:
        progress = UserProgress(
            user_id=user_id,
            question_id=question_id,
            user_answer=user_answer,
            is_correct=is_correct,
        )
        db.add(progress)
        db.commit()
        db.refresh(progress)
        return progress

    def get_recent_subject_attempts(
        self,
        db: Session,
        *,
        user_id: str,
        subject: str,
        limit: int = 3,
    ) -> list[UserProgress]:
        return (
            db.query(UserProgress)
            .join(Question, Question.id == UserProgress.question_id)
            .filter(UserProgress.user_id == user_id, Question.subject == subject)
            .order_by(UserProgress.timestamp.desc())
            .limit(limit)
            .all()
        )


user_progress_crud = CRUDUserProgress()
