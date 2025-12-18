"""
Enrollment model for the AI Robotics Course Platform.

This module defines the Enrollment entity and its relationships with other entities
in the system, following the specifications from the data model.
"""

from sqlalchemy import Column, String, Integer, DateTime, Float, Enum as SQLEnum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from enum import Enum
from backend.src.database.connection import Base


class EnrollmentStatus(Enum):
    """Enumeration for enrollment status."""
    ENROLLED = "enrolled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    DROPPED = "dropped"


class Enrollment(Base):
    """
    Enrollment entity representing student enrollment in a course.

    Fields:
    - id: UUID (primary key)
    - student_id: UUID (foreign key to Student)
    - course_id: UUID (foreign key to Course)
    - enrollment_date: DateTime
    - start_date: DateTime
    - completion_date: DateTime (nullable)
    - status: Enum (enrolled, in_progress, completed, dropped)
    - progress_percentage: Float (0.0 to 100.0)
    - created_at: DateTime
    - updated_at: DateTime
    """

    __tablename__ = "enrollments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    student_id = Column(UUID(as_uuid=True), ForeignKey("students.id"), nullable=False)
    course_id = Column(UUID(as_uuid=True), ForeignKey("courses.id"), nullable=False)
    enrollment_date = Column(DateTime(timezone=True), server_default=func.now())
    start_date = Column(DateTime(timezone=True))
    completion_date = Column(DateTime(timezone=True))
    status = Column(SQLEnum(EnrollmentStatus), nullable=False, default=EnrollmentStatus.ENROLLED)
    progress_percentage = Column(Float, nullable=False, default=0.0)  # 0.0 to 100.0
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    student = relationship("Student", back_populates="enrollments")
    course = relationship("Course", back_populates="enrollments")
    progress_records = relationship("Progress", back_populates="enrollment", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Enrollment(id={self.id}, student_id={self.student_id}, course_id={self.course_id}, status='{self.status.value}')>"

    def to_dict(self):
        """Convert the Enrollment object to a dictionary representation."""
        return {
            "id": str(self.id),
            "student_id": str(self.student_id),
            "course_id": str(self.course_id),
            "enrollment_date": self.enrollment_date.isoformat() if self.enrollment_date else None,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "completion_date": self.completion_date.isoformat() if self.completion_date else None,
            "status": self.status.value,
            "progress_percentage": self.progress_percentage,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

    @staticmethod
    def validate_progress_percentage(percentage: float) -> bool:
        """Validate the progress percentage."""
        if percentage is None or percentage < 0.0 or percentage > 100.0:
            return False
        return True

    def update_progress(self, new_percentage: float):
        """Update the progress percentage and potentially the status."""
        if self.validate_progress_percentage(new_percentage):
            self.progress_percentage = new_percentage

            # Update status based on progress
            if new_percentage == 100.0 and self.status != EnrollmentStatus.COMPLETED:
                self.status = EnrollmentStatus.COMPLETED
                self.completion_date = func.now()
            elif new_percentage > 0.0 and self.status == EnrollmentStatus.ENROLLED:
                self.status = EnrollmentStatus.IN_PROGRESS