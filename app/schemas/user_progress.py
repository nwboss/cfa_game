from datetime import datetime

from pydantic import BaseModel, ConfigDict


class UserProgressRead(BaseModel):
    id: int
    user_id: str
    question_id: int
    user_answer: str
    is_correct: bool
    timestamp: datetime

    model_config = ConfigDict(from_attributes=True)
