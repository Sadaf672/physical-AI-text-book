"""
Lesson model for the AI Robotics Course Platform.

This module defines the Lesson entity and its relationships with other entities
in the system, following the specifications from the data model.
"""

from sqlalchemy import Column, String, Integer, DateTime, Text, Enum as SQLEnum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from enum import Enum
from backend.src.database.connection import Base


class LessonType(Enum):
    """Enumeration for lesson types."""
    THEORY = "theory"
    PRACTICAL = "practical"
    ASSIGNMENT = "assignment"
    CAPSTONE = "capstone"


class Lesson(Base):
    """
    Lesson entity representing an individual lesson within a module.

    Fields:
    - id: UUID (primary key)
    - module_id: UUID (foreign key to Module)
    - title: String
    - content: Text (Markdown format)
    - lesson_type: Enum (theory, practical, assignment, capstone)
    - duration: Integer (in minutes)
    - video_url: String (optional)
    - created_at: DateTime
    - updated_at: DateTime
    """

    __tablename__ = "lessons"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    module_id = Column(UUID(as_uuid=True), ForeignKey("modules.id"), nullable=False)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)  # Markdown format
    lesson_type = Column(SQLEnum(LessonType), nullable=False)
    duration = Column(Integer)  # in minutes, optional
    video_url = Column(String(500))  # optional
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    module = relationship("Module", back_populates="lessons")
    activities = relationship("Activity", back_populates="lesson", cascade="all, delete-orphan")
    assessments = relationship("Assessment", back_populates="lesson", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Lesson(id={self.id}, title='{self.title}', type='{self.lesson_type.value}')>"

    def to_dict(self):
        """Convert the Lesson object to a dictionary representation."""
        return {
            "id": str(self.id),
            "module_id": str(self.module_id),
            "title": self.title,
            "content": self.content,
            "lesson_type": self.lesson_type.value,
            "duration": self.duration,
            "video_url": self.video_url,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

    @staticmethod
    def validate_title(title: str) -> bool:
        """Validate the lesson title."""
        if not title or len(title) < 1 or len(title) > 200:
            return False
        return True

    @staticmethod
    def validate_content(content: str) -> bool:
        """Validate the lesson content."""
        if content is None:
            return False
        return True

    @staticmethod
    def validate_duration(duration: int) -> bool:
        """Validate the lesson duration."""
        if duration is not None and duration <= 0:
            return False
        return True

    @staticmethod
    def validate_video_url(video_url: str) -> bool:
        """Validate the video URL format."""
        if video_url:
            # Simple validation - check if it starts with http/https
            return video_url.startswith(('http://', 'https://'))
        return True