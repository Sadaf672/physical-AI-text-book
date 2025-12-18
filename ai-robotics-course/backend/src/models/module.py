"""
Module model for the AI Robotics Course Platform.

This module defines the Module entity and its relationships with other entities
in the system, following the specifications from the data model.
"""

from sqlalchemy import Column, String, Integer, DateTime, Text, Enum as SQLEnum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from enum import Enum
from backend.src.database.connection import Base


class ModuleType(Enum):
    """Enumeration for module types (corresponding to course modules)."""
    ROS2_NERVOUS_SYSTEM = "ROS 2 Nervous System"
    DIGITAL_TWIN = "Digital Twin"
    NVIDIA_ISAAC_BRAIN = "NVIDIA Isaac Brain"
    VISION_LANGUAGE_ACTION = "Vision-Language-Action"


class Module(Base):
    """
    Module entity representing a specific module within a course (ROS 2, Digital Twin, etc.).

    Fields:
    - id: UUID (primary key)
    - course_id: UUID (foreign key to Course)
    - title: String (e.g., "ROS 2 Nervous System")
    - description: Text
    - order: Integer (sequence in course)
    - duration: Integer (in hours)
    - prerequisites: Text (JSON array of module IDs)
    - created_at: DateTime
    - updated_at: DateTime
    """

    __tablename__ = "modules"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    course_id = Column(UUID(as_uuid=True), ForeignKey("courses.id"), nullable=False)
    title = Column(String(100), nullable=False)
    description = Column(Text, nullable=False)
    order = Column(Integer, nullable=False)  # sequence in course
    duration = Column(Integer, nullable=False)  # in hours
    prerequisites = Column(Text)  # JSON array of module IDs
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    course = relationship("Course", back_populates="modules")
    lessons = relationship("Lesson", back_populates="module", cascade="all, delete-orphan")
    simulation_configs = relationship("SimulationConfig", back_populates="module", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Module(id={self.id}, title='{self.title}', order={self.order})>"

    def to_dict(self):
        """Convert the Module object to a dictionary representation."""
        return {
            "id": str(self.id),
            "course_id": str(self.course_id),
            "title": self.title,
            "description": self.description,
            "order": self.order,
            "duration": self.duration,
            "prerequisites": self.prerequisites,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

    @staticmethod
    def validate_title(title: str) -> bool:
        """Validate the module title."""
        if not title or len(title) < 3 or len(title) > 100:
            return False
        return True

    @staticmethod
    def validate_order(order: int) -> bool:
        """Validate the module order."""
        if order < 0:
            return False
        return True

    @staticmethod
    def validate_duration(duration: int) -> bool:
        """Validate the module duration."""
        if duration <= 0:
            return False
        return True