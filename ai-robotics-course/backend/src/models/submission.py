"""
Submission model for the AI Robotics Course Platform.

This module defines the Submission entity and its relationships with other entities
in the system, following the specifications from the data model.
"""

from sqlalchemy import Column, String, Integer, DateTime, Text, Enum as SQLEnum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from enum import Enum
from backend.src.database.connection import Base


class SubmissionType(Enum):
    """Enumeration for submission types."""
    CODE = "code"
    FILE = "file"
    SIMULATION_RESULT = "simulation_result"
    HARDWARE_DATA = "hardware_data"


class SubmissionStatus(Enum):
    """Enumeration for submission status."""
    PENDING = "pending"
    GRADED = "graded"
    RETURNED = "returned"


class Submission(Base):
    """
    Submission entity representing student submission for an activity.

    Fields:
    - id: UUID (primary key)
    - activity_id: UUID (foreign key to Activity)
    - student_id: UUID (foreign key to Student)
    - submission_type: Enum (code, file, simulation_result, hardware_data)
    - content: Text or JSON (submission content)
    - submitted_at: DateTime
    - status: Enum (pending, graded, returned)
    - feedback: Text (instructor feedback)
    - grade_id: UUID (foreign key to Grade, nullable)
    - created_at: DateTime
    - updated_at: DateTime
    """

    __tablename__ = "submissions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    activity_id = Column(UUID(as_uuid=True), ForeignKey("activities.id"), nullable=False)
    student_id = Column(UUID(as_uuid=True), ForeignKey("students.id"), nullable=False)
    submission_type = Column(SQLEnum(SubmissionType), nullable=False)
    content = Column(Text)  # submission content (could be code, file path, JSON data, etc.)
    submitted_at = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(SQLEnum(SubmissionStatus), nullable=False, default=SubmissionStatus.PENDING)
    feedback = Column(Text)  # instructor feedback
    grade_id = Column(UUID(as_uuid=True), ForeignKey("grades.id"))  # nullable
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    activity = relationship("Activity", back_populates="submissions")
    student = relationship("Student", back_populates="submissions")
    grade = relationship("Grade")  # nullable

    def __repr__(self):
        return f"<Submission(id={self.id}, student_id={self.student_id}, type='{self.submission_type.value}', status='{self.status.value}')>"

    def to_dict(self):
        """Convert the Submission object to a dictionary representation."""
        return {
            "id": str(self.id),
            "activity_id": str(self.activity_id),
            "student_id": str(self.student_id),
            "submission_type": self.submission_type.value,
            "content": self.content,
            "submitted_at": self.submitted_at.isoformat() if self.submitted_at else None,
            "status": self.status.value,
            "feedback": self.feedback,
            "grade_id": str(self.grade_id) if self.grade_id else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

    @staticmethod
    def validate_content(content: str) -> bool:
        """Validate the submission content."""
        # Content can be empty for some submission types (e.g., hardware data)
        # but should not be None
        return content is not None

    def mark_as_graded(self, feedback: str = None):
        """Mark the submission as graded."""
        self.status = SubmissionStatus.GRADED
        if feedback:
            self.feedback = feedback

    def mark_as_returned(self, feedback: str = None):
        """Mark the submission as returned to student."""
        self.status = SubmissionStatus.RETURNED
        if feedback:
            self.feedback = feedback