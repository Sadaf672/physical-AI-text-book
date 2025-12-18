"""
Progress model for the AI Robotics Course Platform.

This module defines the Progress entity and its relationships with other entities
in the system, following the specifications from the data model.
"""

from sqlalchemy import Column, String, Integer, DateTime, Float, Enum as SQLEnum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from enum import Enum
from backend.src.database.connection import Base


class ProgressType(Enum):
    """Enumeration for progress types."""
    MODULE = "module"
    LESSON = "lesson"
    ACTIVITY = "activity"


class ProgressStatus(Enum):
    """Enumeration for progress status."""
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class Progress(Base):
    """
    Progress entity representing student progress tracking for specific modules/lessons.

    Fields:
    - id: UUID (primary key)
    - enrollment_id: UUID (foreign key to Enrollment)
    - module_id: UUID (foreign key to Module, nullable)
    - lesson_id: UUID (foreign key to Lesson, nullable)
    - activity_id: UUID (foreign key to Activity, nullable)
    - progress_type: Enum (module, lesson, activity)
    - status: Enum (not_started, in_progress, completed)
    - completion_percentage: Float (0.0 to 100.0)
    - time_spent: Integer (in seconds)
    - last_access: DateTime
    - metadata: JSON (activity-specific progress data)
    - created_at: DateTime
    - updated_at: DateTime
    """

    __tablename__ = "progress"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    enrollment_id = Column(UUID(as_uuid=True), ForeignKey("enrollments.id"), nullable=False)
    module_id = Column(UUID(as_uuid=True), ForeignKey("modules.id"))  # nullable
    lesson_id = Column(UUID(as_uuid=True), ForeignKey("lessons.id"))  # nullable
    activity_id = Column(UUID(as_uuid=True), ForeignKey("activities.id"))  # nullable
    progress_type = Column(SQLEnum(ProgressType), nullable=False)
    status = Column(SQLEnum(ProgressStatus), nullable=False, default=ProgressStatus.NOT_STARTED)
    completion_percentage = Column(Float, nullable=False, default=0.0)  # 0.0 to 100.0
    time_spent = Column(Integer, nullable=False, default=0)  # in seconds
    last_access = Column(DateTime(timezone=True))
    metadata = Column(String)  # JSON string for activity-specific progress data
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    enrollment = relationship("Enrollment", back_populates="progress_records")
    module = relationship("Module")
    lesson = relationship("Lesson")
    activity = relationship("Activity")

    def __repr__(self):
        return f"<Progress(id={self.id}, enrollment_id={self.enrollment_id}, type='{self.progress_type.value}', status='{self.status.value}')>"

    def to_dict(self):
        """Convert the Progress object to a dictionary representation."""
        return {
            "id": str(self.id),
            "enrollment_id": str(self.enrollment_id),
            "module_id": str(self.module_id) if self.module_id else None,
            "lesson_id": str(self.lesson_id) if self.lesson_id else None,
            "activity_id": str(self.activity_id) if self.activity_id else None,
            "progress_type": self.progress_type.value,
            "status": self.status.value,
            "completion_percentage": self.completion_percentage,
            "time_spent": self.time_spent,
            "last_access": self.last_access.isoformat() if self.last_access else None,
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

    @staticmethod
    def validate_completion_percentage(percentage: float) -> bool:
        """Validate the completion percentage."""
        if percentage is None or percentage < 0.0 or percentage > 100.0:
            return False
        return True

    @staticmethod
    def validate_time_spent(time_spent: int) -> bool:
        """Validate the time spent value."""
        if time_spent is None or time_spent < 0:
            return False
        return True

    def update_progress(self, new_percentage: float, time_increment: int = 0):
        """Update progress percentage and time spent."""
        if self.validate_completion_percentage(new_percentage):
            self.completion_percentage = new_percentage

            # Update status based on percentage
            if new_percentage == 100.0:
                self.status = ProgressStatus.COMPLETED
            elif new_percentage > 0.0:
                self.status = ProgressStatus.IN_PROGRESS
            else:
                self.status = ProgressStatus.NOT_STARTED

        if self.validate_time_spent(time_increment):
            self.time_spent += time_increment
            self.last_access = func.now()