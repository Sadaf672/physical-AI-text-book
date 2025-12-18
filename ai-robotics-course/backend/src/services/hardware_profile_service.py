"""
HardwareProfile service for the AI Robotics Course Platform.

This module provides business logic for managing hardware profiles, including
creation, retrieval, updating, and deletion of hardware profile entities.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import and_, or_, func
from backend.src.models.hardware_profile import HardwareProfile, RobotType, ConnectionType
from backend.src.models.robotics_project import RoboticsProject
from backend.src.models.student import Student
from backend.src.models.course import Course
from backend.src.models.module import Module
from backend.src.models.lesson import Lesson
from backend.src.api.helpers import handle_validation_error, handle_not_found
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class HardwareProfileService:
    """Service class for handling hardware profile-related business logic."""

    @staticmethod
    def create_hardware_profile(
        db: Session,
        name: str,
        robot_type: str,
        connection_type: str,
        parameters: Optional[str] = None,
        sensors: Optional[str] = None,
        actuators: Optional[str] = None
    ) -> HardwareProfile:
        """
        Create a new hardware profile.

        Args:
            db: Database session
            name: Name of the hardware profile
            robot_type: Type of robot (unitree_go1, unitree_a1, hiwonder_r1, custom)
            connection_type: Type of connection (ros2, direct_serial, network)
            parameters: JSON string for hardware-specific parameters (optional)
            sensors: JSON string for list of connected sensors (optional)
            actuators: JSON string for list of actuators (optional)

        Returns:
            Created HardwareProfile object
        """
        # Validate inputs
        if not HardwareProfile.validate_name(name):
            raise handle_validation_error(f"Invalid hardware profile name: {name}. Name must be 1-200 characters.")

        if parameters and not HardwareProfile.validate_json_config(parameters):
            raise handle_validation_error("Invalid parameters JSON format.")

        if sensors and not HardwareProfile.validate_json_config(sensors):
            raise handle_validation_error("Invalid sensors JSON format.")

        if actuators and not HardwareProfile.validate_json_config(actuators):
            raise handle_validation_error("Invalid actuators JSON format.")

        # Validate robot type
        try:
            robot_type_enum = RobotType(robot_type.lower())
        except ValueError:
            raise handle_validation_error(f"Invalid robot type: {robot_type}. Must be one of {[e.value for e in RobotType]}")

        # Validate connection type
        try:
            connection_type_enum = ConnectionType(connection_type.lower())
        except ValueError:
            raise handle_validation_error(f"Invalid connection type: {connection_type}. Must be one of {[e.value for e in ConnectionType]}")

        # Create hardware profile object
        hw_profile = HardwareProfile(
            name=name,
            robot_type=robot_type_enum,
            connection_type=connection_type_enum,
            parameters=parameters,
            sensors=sensors,
            actuators=actuators
        )

        try:
            db.add(hw_profile)
            db.commit()
            db.refresh(hw_profile)
            logger.info(f"Hardware profile created successfully: {hw_profile.id}")
            return hw_profile
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error creating hardware profile: {e}")
            raise handle_validation_error("Hardware profile creation failed due to a database constraint violation.")

    @staticmethod
    def get_hardware_profile_by_id(db: Session, profile_id: str) -> Optional[HardwareProfile]:
        """
        Retrieve a hardware profile by its ID.

        Args:
            db: Database session
            profile_id: ID of the hardware profile to retrieve

        Returns:
            HardwareProfile object if found, None otherwise
        """
        hw_profile = db.query(HardwareProfile).filter(HardwareProfile.id == profile_id).first()
        if not hw_profile:
            logger.warning(f"Hardware profile not found: {profile_id}")
            return None
        return hw_profile

    @staticmethod
    def get_hardware_profile_by_id_or_404(db: Session, profile_id: str, request_id: Optional[str] = None) -> HardwareProfile:
        """
        Retrieve a hardware profile by its ID or raise a 404 error.

        Args:
            db: Database session
            profile_id: ID of the hardware profile to retrieve
            request_id: Optional request identifier

        Returns:
            HardwareProfile object if found

        Raises:
            HTTPException with 404 status if profile not found
        """
        hw_profile = HardwareProfileService.get_hardware_profile_by_id(db, profile_id)
        if not hw_profile:
            raise handle_not_found("hardware_profile", profile_id, request_id)
        return hw_profile

    @staticmethod
    def get_hardware_profiles_by_robot_type(db: Session, robot_type: str, skip: int = 0, limit: int = 100) -> List[HardwareProfile]:
        """
        Retrieve all hardware profiles of a specific robot type.

        Args:
            db: Database session
            robot_type: Type of robot to filter by
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of HardwareProfile objects
        """
        try:
            robot_type_enum = RobotType(robot_type.lower())
            hw_profiles = (
                db.query(HardwareProfile)
                .filter(HardwareProfile.robot_type == robot_type_enum)
                .offset(skip)
                .limit(limit)
                .all()
            )
            return hw_profiles
        except ValueError:
            raise handle_validation_error(f"Invalid robot type: {robot_type}. Must be one of {[e.value for e in RobotType]}")

    @staticmethod
    def get_hardware_profiles_by_connection_type(db: Session, connection_type: str, skip: int = 0, limit: int = 100) -> List[HardwareProfile]:
        """
        Retrieve all hardware profiles with a specific connection type.

        Args:
            db: Database session
            connection_type: Type of connection to filter by
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of HardwareProfile objects
        """
        try:
            connection_type_enum = ConnectionType(connection_type.lower())
            hw_profiles = (
                db.query(HardwareProfile)
                .filter(HardwareProfile.connection_type == connection_type_enum)
                .offset(skip)
                .limit(limit)
                .all()
            )
            return hw_profiles
        except ValueError:
            raise handle_validation_error(f"Invalid connection type: {connection_type}. Must be one of {[e.value for e in ConnectionType]}")

    @staticmethod
    def update_hardware_profile(
        db: Session,
        profile_id: str,
        name: Optional[str] = None,
        robot_type: Optional[str] = None,
        connection_type: Optional[str] = None,
        parameters: Optional[str] = None,
        sensors: Optional[str] = None,
        actuators: Optional[str] = None
    ) -> Optional[HardwareProfile]:
        """
        Update an existing hardware profile.

        Args:
            db: Database session
            profile_id: ID of the profile to update
            name: New name (optional)
            robot_type: New robot type (optional)
            connection_type: New connection type (optional)
            parameters: New parameters (optional)
            sensors: New sensors (optional)
            actuators: New actuators (optional)

        Returns:
            Updated HardwareProfile object if successful, None if profile not found
        """
        hw_profile = HardwareProfileService.get_hardware_profile_by_id(db, profile_id)
        if not hw_profile:
            return None

        # Update fields if provided
        if name is not None:
            if not HardwareProfile.validate_name(name):
                raise handle_validation_error(f"Invalid hardware profile name: {name}. Name must be 1-200 characters.")
            hw_profile.name = name

        if robot_type is not None:
            try:
                robot_type_enum = RobotType(robot_type.lower())
                hw_profile.robot_type = robot_type_enum
            except ValueError:
                raise handle_validation_error(f"Invalid robot type: {robot_type}. Must be one of {[e.value for e in RobotType]}")

        if connection_type is not None:
            try:
                connection_type_enum = ConnectionType(connection_type.lower())
                hw_profile.connection_type = connection_type_enum
            except ValueError:
                raise handle_validation_error(f"Invalid connection type: {connection_type}. Must be one of {[e.value for e in ConnectionType]}")

        if parameters is not None:
            if parameters and not HardwareProfile.validate_json_config(parameters):
                raise handle_validation_error("Invalid parameters JSON format.")
            hw_profile.parameters = parameters

        if sensors is not None:
            if sensors and not HardwareProfile.validate_json_config(sensors):
                raise handle_validation_error("Invalid sensors JSON format.")
            hw_profile.sensors = sensors

        if actuators is not None:
            if actuators and not HardwareProfile.validate_json_config(actuators):
                raise handle_validation_error("Invalid actuators JSON format.")
            hw_profile.actuators = actuators

        # Update the timestamp
        hw_profile.updated_at = func.now()

        try:
            db.commit()
            db.refresh(hw_profile)
            logger.info(f"Hardware profile updated successfully: {hw_profile.id}")
            return hw_profile
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error updating hardware profile: {e}")
            raise handle_validation_error("Hardware profile update failed due to a database constraint violation.")

    @staticmethod
    def delete_hardware_profile(db: Session, profile_id: str) -> bool:
        """
        Delete a hardware profile by its ID.

        Args:
            db: Database session
            profile_id: ID of the profile to delete

        Returns:
            True if profile was deleted, False if profile was not found
        """
        hw_profile = HardwareProfileService.get_hardware_profile_by_id(db, profile_id)
        if not hw_profile:
            return False

        try:
            db.delete(hw_profile)
            db.commit()
            logger.info(f"Hardware profile deleted successfully: {profile_id}")
            return True
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error deleting hardware profile: {e}")
            raise handle_validation_error("Hardware profile deletion failed due to existing dependencies.")

    @staticmethod
    def get_hardware_profile_with_robots_info(db: Session, profile_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a hardware profile with additional information about connected robots.

        Args:
            db: Database session
            profile_id: ID of the profile

        Returns:
            Dictionary with profile and related information
        """
        hw_profile = HardwareProfileService.get_hardware_profile_by_id(db, profile_id)
        if not hw_profile:
            return None

        # In a real implementation, we would connect to the actual hardware
        # to get status and information. For now, we'll just return the profile data.
        return {
            "hardware_profile": hw_profile.to_dict(),
            "connected_robots_count": 0,  # Placeholder - would come from actual connection status
            "status": "offline"  # Placeholder - would come from actual connection status
        }

    @staticmethod
    def get_hardware_profile_statistics(db: Session, profile_id: str) -> Dict[str, Any]:
        """
        Get comprehensive statistics for a hardware profile.

        Args:
            db: Database session
            profile_id: ID of the profile

        Returns:
            Dictionary with profile statistics
        """
        hw_profile = HardwareProfileService.get_hardware_profile_by_id_or_404(db, profile_id)

        stats = {
            "profile_id": hw_profile.id,
            "name": hw_profile.name,
            "robot_type": hw_profile.robot_type.value,
            "connection_type": hw_profile.connection_type.value,
            "parameters_available": hw_profile.parameters is not None,
            "sensors_config_available": hw_profile.sensors is not None,
            "actuators_config_available": hw_profile.actuators is not None,
            "created_at": hw_profile.created_at.isoformat() if hw_profile.created_at else None,
            "updated_at": hw_profile.updated_at.isoformat() if hw_profile.updated_at else None
        }

        return stats

    @staticmethod
    def search_hardware_profiles(db: Session, search_term: str, skip: int = 0, limit: int = 100) -> List[HardwareProfile]:
        """
        Search for hardware profiles by name.

        Args:
            db: Database session
            search_term: Term to search for
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of HardwareProfile objects matching the search term
        """
        hw_profiles = (
            db.query(HardwareProfile)
            .filter(HardwareProfile.name.ilike(f"%{search_term}%"))
            .offset(skip)
            .limit(limit)
            .all()
        )
        return hw_profiles

    @staticmethod
    def get_hardware_profiles_by_multiple_criteria(
        db: Session,
        robot_type: Optional[str] = None,
        connection_type: Optional[str] = None,
        search_term: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[HardwareProfile]:
        """
        Get hardware profiles with multiple filter criteria.

        Args:
            db: Database session
            robot_type: Robot type to filter by (optional)
            connection_type: Connection type to filter by (optional)
            search_term: Term to search for in name (optional)
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of HardwareProfile objects
        """
        query = db.query(HardwareProfile)

        if robot_type:
            try:
                robot_type_enum = RobotType(robot_type.lower())
                query = query.filter(HardwareProfile.robot_type == robot_type_enum)
            except ValueError:
                raise handle_validation_error(f"Invalid robot type: {robot_type}. Must be one of {[e.value for e in RobotType]}")

        if connection_type:
            try:
                connection_type_enum = ConnectionType(connection_type.lower())
                query = query.filter(HardwareProfile.connection_type == connection_type_enum)
            except ValueError:
                raise handle_validation_error(f"Invalid connection type: {connection_type}. Must be one of {[e.value for e in ConnectionType]}")

        if search_term:
            query = query.filter(HardwareProfile.name.ilike(f"%{search_term}%"))

        hw_profiles = query.offset(skip).limit(limit).all()
        return hw_profiles

    @staticmethod
    def get_robot_type_distribution(db: Session) -> Dict[str, int]:
        """
        Get the distribution of hardware profiles by robot type.

        Args:
            db: Database session

        Returns:
            Dictionary with robot type counts
        """
        types = db.query(HardwareProfile.robot_type, func.count(HardwareProfile.id)).group_by(HardwareProfile.robot_type).all()

        distribution = {}
        for robot_type, count in types:
            distribution[robot_type.value] = count

        return distribution

    @staticmethod
    def get_connection_type_distribution(db: Session) -> Dict[str, int]:
        """
        Get the distribution of hardware profiles by connection type.

        Args:
            db: Database session

        Returns:
            Dictionary with connection type counts
        """
        types = db.query(HardwareProfile.connection_type, func.count(HardwareProfile.id)).group_by(HardwareProfile.connection_type).all()

        distribution = {}
        for conn_type, count in types:
            distribution[conn_type.value] = count

        return distribution

    @staticmethod
    def get_related_robotics_projects(db: Session, profile_id: str) -> List[RoboticsProject]:
        """
        Get all robotics projects that use this hardware profile.

        Note: This is a placeholder implementation as the actual relationship
        between HardwareProfile and RoboticsProject would need to be defined in the schema.

        Args:
            db: Database session
            profile_id: ID of the hardware profile

        Returns:
            List of RoboticsProject objects
        """
        # In a real implementation, this would return projects that reference this hardware profile
        # For now, returning an empty list
        return []

    @staticmethod
    def validate_hardware_compatibility(
        db: Session,
        profile_id: str,
        required_robot_type: Optional[str] = None,
        required_connection_type: Optional[str] = None
    ) -> bool:
        """
        Validate if a hardware profile is compatible with certain requirements.

        Args:
            db: Database session
            profile_id: ID of the hardware profile to validate
            required_robot_type: Required robot type (optional)
            required_connection_type: Required connection type (optional)

        Returns:
            True if compatible, False otherwise
        """
        hw_profile = HardwareProfileService.get_hardware_profile_by_id_or_404(db, profile_id)

        if required_robot_type:
            try:
                required_robot_type_enum = RobotType(required_robot_type.lower())
                if hw_profile.robot_type != required_robot_type_enum:
                    return False
            except ValueError:
                raise handle_validation_error(f"Invalid robot type: {required_robot_type}. Must be one of {[e.value for e in RobotType]}")

        if required_connection_type:
            try:
                required_connection_type_enum = ConnectionType(required_connection_type.lower())
                if hw_profile.connection_type != required_connection_type_enum:
                    return False
            except ValueError:
                raise handle_validation_error(f"Invalid connection type: {required_connection_type}. Must be one of {[e.value for e in ConnectionType]}")

        return True


# Example usage and testing
if __name__ == "__main__":
    print("HardwareProfile Service initialized")
    # This would typically be tested through the API layer