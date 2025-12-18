"""
AIBrain model for the AI Robotics Course Platform.

This module defines the AIBrain entity and its relationships with other entities
in the system, following the specifications from the data model.
"""

from sqlalchemy import Column, String, Integer, DateTime, Text, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
from enum import Enum
from backend.src.database.connection import Base


class AIModelType(Enum):
    """Enumeration for AI model types."""
    WHISPER = "whisper"
    LLM = "llm"
    VLA = "vla"
    CUSTOM = "custom"


class AIFramework(Enum):
    """Enumeration for AI frameworks."""
    PYTORCH = "pytorch"
    TENSORFLOW = "tensorflow"
    TENSORFLOW_LITE = "tensorflow_lite"


class AIBrain(Base):
    """
    AIBrain entity representing AI model configuration for robotics control.

    Fields:
    - id: UUID (primary key)
    - name: String
    - model_type: Enum (whisper, llm, vla, custom)
    - framework: Enum (pytorch, tensorflow, tensorflow_lite)
    - model_path: String (path to model file)
    - input_format: String (description of input format)
    - output_format: String (description of output format)
    - parameters: JSON (model-specific parameters)
    - created_at: DateTime
    - updated_at: DateTime
    """

    __tablename__ = "ai_brains"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(200), nullable=False)
    model_type = Column(SQLEnum(AIModelType), nullable=False)
    framework = Column(SQLEnum(AIFramework), nullable=False)
    model_path = Column(String(500), nullable=False)  # path to model file
    input_format = Column(String(500), nullable=False)  # description of input format
    output_format = Column(String(500), nullable=False)  # description of output format
    parameters = Column(String)  # JSON string for model-specific parameters
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<AIBrain(id={self.id}, name='{self.name}', type='{self.model_type.value}', framework='{self.framework.value}')>"

    def to_dict(self):
        """Convert the AIBrain object to a dictionary representation."""
        return {
            "id": str(self.id),
            "name": self.name,
            "model_type": self.model_type.value,
            "framework": self.framework.value,
            "model_path": self.model_path,
            "input_format": self.input_format,
            "output_format": self.output_format,
            "parameters": self.parameters,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

    @staticmethod
    def validate_name(name: str) -> bool:
        """Validate the AI model name."""
        if not name or len(name) < 1 or len(name) > 200:
            return False
        return True

    @staticmethod
    def validate_model_path(model_path: str) -> bool:
        """Validate the model path."""
        if not model_path or len(model_path) > 500:
            return False
        return True

    @staticmethod
    def validate_formats(input_format: str, output_format: str) -> bool:
        """Validate input and output formats."""
        if not input_format or not output_format:
            return False
        if len(input_format) > 500 or len(output_format) > 500:
            return False
        return True

    @staticmethod
    def validate_parameters(parameters: str) -> bool:
        """Validate the parameters JSON string."""
        if parameters:
            import json
            try:
                json.loads(parameters)
                return True
            except json.JSONDecodeError:
                return False
        return True