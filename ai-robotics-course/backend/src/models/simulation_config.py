"""
SimulationConfig model for the AI Robotics Course Platform.

This module defines the SimulationConfig entity and its relationships with other entities
in the system, following the specifications from the data model.
"""

from sqlalchemy import Column, String, Integer, DateTime, Text, Enum as SQLEnum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from enum import Enum
from backend.src.database.connection import Base


class EnvironmentType(Enum):
    """Enumeration for simulation environment types."""
    GAZEBO = "gazebo"
    UNITY = "unity"
    ISAAC_SIM = "isaac_sim"
    CUSTOM = "custom"


class SimulationConfig(Base):
    """
    SimulationConfig entity representing configuration for robotics simulation environments.

    Fields:
    - id: UUID (primary key)
    - module_id: UUID (foreign key to Module)
    - name: String
    - environment_type: Enum (gazebo, unity, isaac_sim, custom)
    - config_file_path: String
    - robot_model: String (URDF or model reference)
    - sensors_config: JSON (sensor configuration)
    - physics_config: JSON (physics parameters)
    - created_at: DateTime
    - updated_at: DateTime
    """

    __tablename__ = "simulation_configs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    module_id = Column(UUID(as_uuid=True), ForeignKey("modules.id"), nullable=False)
    name = Column(String(200), nullable=False)
    environment_type = Column(SQLEnum(EnvironmentType), nullable=False)
    config_file_path = Column(String(500))  # path to config file
    robot_model = Column(String(500))  # URDF or model reference
    sensors_config = Column(String)  # JSON string for sensor configuration
    physics_config = Column(String)  # JSON string for physics parameters
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    module = relationship("Module", back_populates="simulation_configs")

    def __repr__(self):
        return f"<SimulationConfig(id={self.id}, name='{self.name}', environment='{self.environment_type.value}')>"

    def to_dict(self):
        """Convert the SimulationConfig object to a dictionary representation."""
        return {
            "id": str(self.id),
            "module_id": str(self.module_id),
            "name": self.name,
            "environment_type": self.environment_type.value,
            "config_file_path": self.config_file_path,
            "robot_model": self.robot_model,
            "sensors_config": self.sensors_config,
            "physics_config": self.physics_config,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

    @staticmethod
    def validate_name(name: str) -> bool:
        """Validate the simulation config name."""
        if not name or len(name) < 1 or len(name) > 200:
            return False
        return True

    @staticmethod
    def validate_config_path(config_path: str) -> bool:
        """Validate the config file path."""
        if config_path and len(config_path) > 500:
            return False
        return True

    @staticmethod
    def validate_robot_model(robot_model: str) -> bool:
        """Validate the robot model reference."""
        if robot_model and len(robot_model) > 500:
            return False
        return True

    @staticmethod
    def validate_json_config(config_str: str) -> bool:
        """Validate a JSON configuration string."""
        if config_str:
            import json
            try:
                json.loads(config_str)
                return True
            except json.JSONDecodeError:
                return False
        return True