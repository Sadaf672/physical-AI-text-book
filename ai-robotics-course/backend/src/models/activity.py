"""
Activity model for the AI Robotics Course Platform.

This module defines the Activity entity and its relationships with other entities
in the system, following the specifications from the data model.
"""

from sqlalchemy import Column, String, Integer, DateTime, Text, Enum as SQLEnum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from enum import Enum
from backend.src.database.connection import Base


class ActivityType(Enum):
    """Enumeration for activity types."""
    SIMULATION = "simulation"
    HARDWARE = "hardware"
    AI_MODEL = "ai_model"
    CODE_EXERCISE = "code_exercise"


class Activity(Base):
    """
    Activity entity representing an interactive activity that students perform.

    Fields:
    - id: UUID (primary key)
    - lesson_id: UUID (foreign key to Lesson)
    - title: String
    - description: Text
    - activity_type: Enum (simulation, hardware, ai_model, code_exercise)
    - instructions: Text (Markdown format)
    - parameters: JSON (activity-specific configuration)
    - created_at: DateTime
    - updated_at: DateTime
    """

    __tablename__ = "activities"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    lesson_id = Column(UUID(as_uuid=True), ForeignKey("lessons.id"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    activity_type = Column(SQLEnum(ActivityType), nullable=False)
    instructions = Column(Text)  # Markdown format
    parameters = Column(String)  # JSON string for activity-specific configuration
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    lesson = relationship("Lesson", back_populates="activities")
    submissions = relationship("Submission", back_populates="activity", cascade="all, delete-orphan")
    progress_records = relationship("Progress", back_populates="activity", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Activity(id={self.id}, title='{self.title}', type='{self.activity_type.value}')>"

    def to_dict(self):
        """Convert the Activity object to a dictionary representation."""
        return {
            "id": str(self.id),
            "lesson_id": str(self.lesson_id),
            "title": self.title,
            "description": self.description,
            "activity_type": self.activity_type.value,
            "instructions": self.instructions,
            "parameters": self.parameters,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

    @staticmethod
    def validate_title(title: str) -> bool:
        """Validate the activity title."""
        if not title or len(title) < 1 or len(title) > 200:
            return False
        return True

    @staticmethod
    def validate_description(description: str) -> bool:
        """Validate the activity description."""
        if not description:
            return False
        return True

    @staticmethod
    def validate_parameters(parameters: str) -> bool:
        """Validate the parameters JSON string."""
        if parameters:
            import json
            try:
                json.loads(parameters)
                return True
            except json.JSONDecodeError:
                return False
        return True