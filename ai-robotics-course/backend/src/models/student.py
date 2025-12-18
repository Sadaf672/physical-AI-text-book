"""
Student model for the AI Robotics Course Platform.

This module defines the Student entity and its relationships with other entities
in the system, following the specifications from the data model.
"""

from sqlalchemy import Column, String, Integer, DateTime, Text, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from enum import Enum
from backend.src.database.connection import Base


class StudentStatus(Enum):
    """Enumeration for student status."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    COMPLETED = "completed"
    DROPPED = "dropped"


class Student(Base):
    """
    Student entity representing a course participant.

    Fields:
    - id: UUID (primary key)
    - email: String (unique)
    - first_name: String
    - last_name: String
    - student_id: String (institutional ID)
    - enrollment_date: DateTime
    - last_access: DateTime
    - status: Enum (active, inactive, completed, dropped)
    - preferences: JSON (user preferences)
    - created_at: DateTime
    - updated_at: DateTime
    """

    __tablename__ = "students"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    student_id = Column(String(100), unique=True)  # institutional ID
    enrollment_date = Column(DateTime(timezone=True))
    last_access = Column(DateTime(timezone=True))
    status = Column(SQLEnum(StudentStatus), nullable=False, default=StudentStatus.ACTIVE)
    preferences = Column(Text)  # JSON string for user preferences
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    enrollments = relationship("Enrollment", back_populates="student", cascade="all, delete-orphan")
    progress_records = relationship("Progress", back_populates="student", cascade="all, delete-orphan")
    submissions = relationship("Submission", back_populates="student", cascade="all, delete-orphan")
    grades = relationship("Grade", back_populates="student", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Student(id={self.id}, email='{self.email}', status='{self.status.value}')>"

    def to_dict(self):
        """Convert the Student object to a dictionary representation."""
        return {
            "id": str(self.id),
            "email": self.email,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "student_id": self.student_id,
            "enrollment_date": self.enrollment_date.isoformat() if self.enrollment_date else None,
            "last_access": self.last_access.isoformat() if self.last_access else None,
            "status": self.status.value,
            "preferences": self.preferences,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate the student email format."""
        if not email:
            return False

        # Simple email validation
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None

    @staticmethod
    def validate_name(name: str) -> bool:
        """Validate first or last name."""
        if not name or len(name) < 1 or len(name) > 100:
            return False
        return True

    @staticmethod
    def validate_student_id(student_id: str) -> bool:
        """Validate the institutional student ID."""
        if student_id and len(student_id) > 100:
            return False
        return True