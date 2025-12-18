"""
Instructor model for the AI Robotics Course Platform.

This module defines the Instructor entity and its relationships with other entities
in the system, following the specifications from the data model.
"""

from sqlalchemy import Column, String, Integer, DateTime, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from backend.src.database.connection import Base


class Instructor(Base):
    """
    Instructor entity representing a course instructor or administrator.

    Fields:
    - id: UUID (primary key)
    - email: String (unique)
    - first_name: String
    - last_name: String
    - employee_id: String (institutional ID)
    - department: String
    - created_at: DateTime
    - updated_at: DateTime
    """

    __tablename__ = "instructors"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    employee_id = Column(String(100), unique=True)  # institutional ID
    department = Column(String(100))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    grades = relationship("Grade", back_populates="grader", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Instructor(id={self.id}, email='{self.email}', name='{self.first_name} {self.last_name}')>"

    def to_dict(self):
        """Convert the Instructor object to a dictionary representation."""
        return {
            "id": str(self.id),
            "email": self.email,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "employee_id": self.employee_id,
            "department": self.department,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate the instructor email format."""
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
    def validate_employee_id(employee_id: str) -> bool:
        """Validate the institutional employee ID."""
        if employee_id and len(employee_id) > 100:
            return False
        return True

    @staticmethod
    def validate_department(department: str) -> bool:
        """Validate the department name."""
        if department and len(department) > 100:
            return False
        return True