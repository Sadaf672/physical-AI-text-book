"""
Course model for the AI Robotics Course Platform.

This module defines the Course entity and its relationships with other entities
in the system, following the specifications from the data model.
"""

from sqlalchemy import Column, String, Integer, DateTime, Text, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
from enum import Enum
from backend.src.database.connection import Base


class CourseDifficulty(Enum):
    """Enumeration for course difficulty levels."""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class CourseStatus(Enum):
    """Enumeration for course status."""
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class Course(Base):
    """
    Course entity representing a complete robotics course with multiple modules.

    Fields:
    - id: UUID (primary key)
    - title: String (e.g., "Physical AI & Humanoid Robotics")
    - description: Text
    - duration: Integer (in hours)
    - difficulty_level: Enum (beginner, intermediate, advanced)
    - created_at: DateTime
    - updated_at: DateTime
    - status: Enum (draft, published, archived)
    """

    __tablename__ = "courses"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(100), nullable=False)
    description = Column(Text, nullable=False)
    duration = Column(Integer, nullable=False)  # in hours
    difficulty_level = Column(SQLEnum(CourseDifficulty), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    status = Column(SQLEnum(CourseStatus), nullable=False, default=CourseStatus.DRAFT)

    # Relationships (defined via back_populates in related models)
    # modules: List[Module] - One-to-Many relationship
    # enrollments: List[Enrollment] - One-to-Many relationship
    # progress_records: List[Progress] - One-to-Many relationship

    def __repr__(self):
        return f"<Course(id={self.id}, title='{self.title}', status='{self.status.value}')>"

    def to_dict(self):
        """Convert the Course object to a dictionary representation."""
        return {
            "id": str(self.id),
            "title": self.title,
            "description": self.description,
            "duration": self.duration,
            "difficulty_level": self.difficulty_level.value,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "status": self.status.value
        }

    @staticmethod
    def validate_title(title: str) -> bool:
        """Validate the course title."""
        if not title or len(title) < 3 or len(title) > 100:
            return False
        return True

    @staticmethod
    def validate_duration(duration: int) -> bool:
        """Validate the course duration."""
        if duration <= 0:
            return False
        return True

    @staticmethod
    def validate_description(description: str) -> bool:
        """Validate the course description."""
        if not description:
            return False
        return True