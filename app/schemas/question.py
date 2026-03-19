from typing import Any

from pydantic import BaseModel, ConfigDict


class QuestionBase(BaseModel):
    subject: str
    difficulty: str
    content: str
    options: dict[str, str]
    concept_id: int | None = None


class QuestionRead(QuestionBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


class QuestionNextQuery(BaseModel):
    user_id: str
    subject: str | None = None
    difficulty: str | None = None


class QuestionSubmit(BaseModel):
    question_id: int
    user_id: str
    user_answer: str


class QuestionResult(BaseModel):
    question_id: int
    user_answer: str
    correct_answer: str
    is_correct: bool
    explanation_hint: str
    xp_gained: int
    gold_gained: int
    hp_change: int
    battle_event: str
    mentor_message: str


class QuestionOptionPayload(BaseModel):
    options: dict[str, Any]
