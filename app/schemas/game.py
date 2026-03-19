from pydantic import BaseModel


class SubjectStatus(BaseModel):
    key: str
    name: str
    stat_name: str
    description: str
    total_questions: int
    answered: int
    correct: int
    accuracy: float
    recommended: bool
    unlocked: bool = True


class PlayerProfile(BaseModel):
    user_id: str
    display_name: str
    level: int
    title: str
    xp: int
    gold: int
    total_answered: int
    total_correct: int
    accuracy: float


class GameDashboardResponse(BaseModel):
    profile: PlayerProfile
    subjects: list[SubjectStatus]
    current_arc: str
