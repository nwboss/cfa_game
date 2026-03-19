from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Concept(Base):
    """Core CFA concept that groups related questions."""

    __tablename__ = "concepts"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True, index=True)
    subject = Column(String(50), nullable=False, index=True)
    summary = Column(Text, nullable=True)

    questions = relationship("Question", back_populates="concept")


class UserProfile(Base):
    """Lightweight player profile used for multi-user login and switching."""

    __tablename__ = "user_profiles"

    user_id = Column(String(64), primary_key=True, index=True)
    display_name = Column(String(80), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_login_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)


class Question(Base):
    """Question bank entry used by the quiz engine."""

    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    subject = Column(String(50), nullable=False, index=True)
    difficulty = Column(String(20), nullable=False, index=True)
    content = Column(Text, nullable=False)
    options = Column(JSON, nullable=False)
    answer = Column(String(1), nullable=False)
    concept_id = Column(Integer, ForeignKey("concepts.id"), nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    concept = relationship("Concept", back_populates="questions")
    progress_records = relationship(
        "UserProgress",
        back_populates="question",
        cascade="all, delete-orphan",
    )


class UserProgress(Base):
    """User answer record for a question."""

    __tablename__ = "user_progress"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(64), nullable=False, index=True)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False, index=True)
    user_answer = Column(String(1), nullable=False)
    is_correct = Column(Boolean, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    question = relationship("Question", back_populates="progress_records")
