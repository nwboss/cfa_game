from pydantic import BaseModel


class AIExplainRequest(BaseModel):
    question_id: int
    user_answer: str
    context: str | None = None


class AITranslateQuestionRequest(BaseModel):
    question_id: int
    target_language: str = "zh-CN"


class AIExplainResponse(BaseModel):
    question_id: int
    subject: str
    question_content: str
    user_answer: str
    correct_answer: str
    options: dict[str, str]
    explanation: str


class AITranslateQuestionResponse(BaseModel):
    question_id: int
    subject: str
    target_language: str
    translated_content: str
    translated_options: dict[str, str]
