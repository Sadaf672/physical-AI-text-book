"""
Assessment model for the AI Robotics Course Platform.

This module defines the Assessment entity and its relationships with other entities
in the system, following the specifications from the data model.
"""

from sqlalchemy import Column, String, Integer, DateTime, Text, Enum as SQLEnum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from enum import Enum
from backend.src.database.connection import Base


class AssessmentType(Enum):
    """Enumeration for assessment types."""
    QUIZ = "quiz"
    PROJECT = "project"
    SIMULATION_TASK = "simulation_task"
    HARDWARE_TASK = "hardware_task"


class Assessment(Base):
    """
    Assessment entity representing evaluation criteria and questions for a lesson.

    Fields:
    - id: UUID (primary key)
    - lesson_id: UUID (foreign key to Lesson)
    - title: String
    - assessment_type: Enum (quiz, project, simulation_task, hardware_task)
    - questions: JSON (array of questions with answers)
    - passing_score: Integer (percentage)
    - time_limit: Integer (in minutes, optional)
    - created_at: DateTime
    - updated_at: DateTime
    """

    __tablename__ = "assessments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    lesson_id = Column(UUID(as_uuid=True), ForeignKey("lessons.id"), nullable=False)
    title = Column(String(200), nullable=False)
    assessment_type = Column(SQLEnum(AssessmentType), nullable=False)
    questions = Column(String)  # JSON string (array of questions with answers)
    passing_score = Column(Integer, nullable=False, default=70)  # percentage
    time_limit = Column(Integer)  # in minutes, optional
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    lesson = relationship("Lesson", back_populates="assessments")
    grades = relationship("Grade", back_populates="assessment", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Assessment(id={self.id}, title='{self.title}', type='{self.assessment_type.value}')>"

    def to_dict(self):
        """Convert the Assessment object to a dictionary representation."""
        return {
            "id": str(self.id),
            "lesson_id": str(self.lesson_id),
            "title": self.title,
            "assessment_type": self.assessment_type.value,
            "questions": self.questions,
            "passing_score": self.passing_score,
            "time_limit": self.time_limit,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

    @staticmethod
    def validate_title(title: str) -> bool:
        """Validate the assessment title."""
        if not title or len(title) < 1 or len(title) > 200:
            return False
        return True

    @staticmethod
    def validate_passing_score(score: int) -> bool:
        """Validate the passing score percentage."""
        if score is None or score < 0 or score > 100:
            return False
        return True

    @staticmethod
    def validate_time_limit(time_limit: int) -> bool:
        """Validate the time limit."""
        if time_limit is not None and time_limit <= 0:
            return False
        return True

    @staticmethod
    def validate_questions(questions: str) -> bool:
        """Validate the questions JSON string."""
        if questions:
            import json
            try:
                parsed = json.loads(questions)
                # Should be an array
                if not isinstance(parsed, list):
                    return False
                return True
            except json.JSONDecodeError:
                return False
        return True