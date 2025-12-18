"""
RoboticsProject model for the AI Robotics Course Platform.

This module defines the RoboticsProject entity and its relationships with other entities
in the system, following the specifications from the data model.
"""

from sqlalchemy import Column, String, Integer, DateTime, Text, Enum as SQLEnum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from enum import Enum
from backend.src.database.connection import Base


class ProjectType(Enum):
    """Enumeration for robotics project types."""
    SIMULATION = "simulation"
    HARDWARE = "hardware"
    HYBRID = "hybrid"


class ProjectStatus(Enum):
    """Enumeration for robotics project status."""
    DRAFT = "draft"
    IN_PROGRESS = "in_progress"
    SUBMITTED = "submitted"
    GRADED = "graded"


class RoboticsProject(Base):
    """
    RoboticsProject entity representing student robotics project combining physical and AI elements.

    Fields:
    - id: UUID (primary key)
    - student_id: UUID (foreign key to Student)
    - title: String
    - description: Text
    - project_type: Enum (simulation, hardware, hybrid)
    - status: Enum (draft, in_progress, submitted, graded)
    - config: JSON (project configuration)
    - created_at: DateTime
    - updated_at: DateTime
    """

    __tablename__ = "robotics_projects"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    student_id = Column(UUID(as_uuid=True), ForeignKey("students.id"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    project_type = Column(SQLEnum(ProjectType), nullable=False)
    status = Column(SQLEnum(ProjectStatus), nullable=False, default=ProjectStatus.DRAFT)
    config = Column(String)  # JSON string for project configuration
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    student = relationship("Student")
    # Note: ProjectSubmission would be another table that references this one

    def __repr__(self):
        return f"<RoboticsProject(id={self.id}, student_id={self.student_id}, title='{self.title}', type='{self.project_type.value}', status='{self.status.value}')>"

    def to_dict(self):
        """Convert the RoboticsProject object to a dictionary representation."""
        return {
            "id": str(self.id),
            "student_id": str(self.student_id),
            "title": self.title,
            "description": self.description,
            "project_type": self.project_type.value,
            "status": self.status.value,
            "config": self.config,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

    @staticmethod
    def validate_title(title: str) -> bool:
        """Validate the project title."""
        if not title or len(title) < 1 or len(title) > 200:
            return False
        return True

    @staticmethod
    def validate_description(description: str) -> bool:
        """Validate the project description."""
        if not description:
            return False
        return True

    @staticmethod
    def validate_config(config: str) -> bool:
        """Validate the project configuration JSON string."""
        if config:
            import json
            try:
                json.loads(config)
                return True
            except json.JSONDecodeError:
                return False
        return True

    def update_status(self, new_status: ProjectStatus):
        """Update the project status."""
        self.status = new_status