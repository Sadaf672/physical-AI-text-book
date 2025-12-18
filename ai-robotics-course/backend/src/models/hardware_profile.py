"""
HardwareProfile model for the AI Robotics Course Platform.

This module defines the HardwareProfile entity and its relationships with other entities
in the system, following the specifications from the data model.
"""

from sqlalchemy import Column, String, Integer, DateTime, Text, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
from enum import Enum
from backend.src.database.connection import Base


class RobotType(Enum):
    """Enumeration for robot types."""
    UNITREE_GO1 = "unitree_go1"
    UNITREE_A1 = "unitree_a1"
    HIWONDER_R1 = "hiwonder_r1"
    CUSTOM = "custom"


class ConnectionType(Enum):
    """Enumeration for connection types."""
    ROS2 = "ros2"
    DIRECT_SERIAL = "direct_serial"
    NETWORK = "network"


class HardwareProfile(Base):
    """
    HardwareProfile entity representing configuration for physical hardware components.

    Fields:
    - id: UUID (primary key)
    - name: String
    - robot_type: Enum (unitree_go1, unitree_a1, hiwonder_r1, custom)
    - connection_type: Enum (ros2, direct_serial, network)
    - parameters: JSON (hardware-specific parameters)
    - sensors: JSON (list of connected sensors)
    - actuators: JSON (list of actuators)
    - created_at: DateTime
    - updated_at: DateTime
    """

    __tablename__ = "hardware_profiles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(200), nullable=False)
    robot_type = Column(SQLEnum(RobotType), nullable=False)
    connection_type = Column(SQLEnum(ConnectionType), nullable=False)
    parameters = Column(String)  # JSON string for hardware-specific parameters
    sensors = Column(String)  # JSON string for list of connected sensors
    actuators = Column(String)  # JSON string for list of actuators
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<HardwareProfile(id={self.id}, name='{self.name}', robot_type='{self.robot_type.value}', connection_type='{self.connection_type.value}')>"

    def to_dict(self):
        """Convert the HardwareProfile object to a dictionary representation."""
        return {
            "id": str(self.id),
            "name": self.name,
            "robot_type": self.robot_type.value,
            "connection_type": self.connection_type.value,
            "parameters": self.parameters,
            "sensors": self.sensors,
            "actuators": self.actuators,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

    @staticmethod
    def validate_name(name: str) -> bool:
        """Validate the hardware profile name."""
        if not name or len(name) < 1 or len(name) > 200:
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