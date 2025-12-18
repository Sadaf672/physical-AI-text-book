"""
Grade model for the AI Robotics Course Platform.

This module defines the Grade entity and its relationships with other entities
in the system, following the specifications from the data model.
"""

from sqlalchemy import Column, String, Integer, DateTime, Float, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from backend.src.database.connection import Base


class Grade(Base):
    """
    Grade entity representing assessment grades for students.

    Fields:
    - id: UUID (primary key)
    - assessment_id: UUID (foreign key to Assessment)
    - student_id: UUID (foreign key to Student)
    - score: Float (0.0 to 100.0)
    - max_score: Float (maximum possible score)
    - feedback: Text (instructor feedback)
    - graded_at: DateTime
    - grader_id: UUID (foreign key to Instructor)
    - created_at: DateTime
    - updated_at: DateTime
    """

    __tablename__ = "grades"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    assessment_id = Column(UUID(as_uuid=True), ForeignKey("assessments.id"), nullable=False)
    student_id = Column(UUID(as_uuid=True), ForeignKey("students.id"), nullable=False)
    score = Column(Float, nullable=False)  # 0.0 to 100.0
    max_score = Column(Float, nullable=False, default=100.0)  # maximum possible score
    feedback = Column(Text)  # instructor feedback
    graded_at = Column(DateTime(timezone=True))
    grader_id = Column(UUID(as_uuid=True), ForeignKey("instructors.id"))  # nullable
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    assessment = relationship("Assessment", back_populates="grades")
    student = relationship("Student", back_populates="grades")
    grader = relationship("Instructor", back_populates="grades")

    def __repr__(self):
        return f"<Grade(id={self.id}, student_id={self.student_id}, score={self.score})>"

    def to_dict(self):
        """Convert the Grade object to a dictionary representation."""
        return {
            "id": str(self.id),
            "assessment_id": str(self.assessment_id),
            "student_id": str(self.student_id),
            "score": self.score,
            "max_score": self.max_score,
            "feedback": self.feedback,
            "graded_at": self.graded_at.isoformat() if self.graded_at else None,
            "grader_id": str(self.grader_id) if self.grader_id else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

    @staticmethod
    def validate_score(score: float) -> bool:
        """Validate the score."""
        if score is None or score < 0.0 or score > 100.0:
            return False
        return True

    @staticmethod
    def validate_max_score(max_score: float) -> bool:
        """Validate the max score."""
        if max_score is None or max_score <= 0.0:
            return False
        return True

    @property
    def percentage(self) -> float:
        """Calculate the percentage score."""
        if self.max_score and self.max_score > 0:
            return (self.score / self.max_score) * 100.0
        return 0.0

    def is_passing(self, passing_score: float = 70.0) -> bool:
        """Check if the grade is passing."""
        return self.percentage >= passing_score