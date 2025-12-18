"""
SimulationConfig service for the AI Robotics Course Platform.

This module provides business logic for managing simulation configurations, including
creation, retrieval, updating, and deletion of simulation configuration entities.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import and_, or_, func
from backend.src.models.simulation_config import SimulationConfig, EnvironmentType
from backend.src.models.module import Module
from backend.src.models.course import Course
from backend.src.models.lesson import Lesson
from backend.src.models.activity import Activity
from backend.src.api.helpers import handle_validation_error, handle_not_found
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SimulationConfigService:
    """Service class for handling simulation configuration-related business logic."""

    @staticmethod
    def create_simulation_config(
        db: Session,
        module_id: str,
        name: str,
        environment_type: str,
        config_file_path: Optional[str] = None,
        robot_model: Optional[str] = None,
        sensors_config: Optional[str] = None,
        physics_config: Optional[str] = None
    ) -> SimulationConfig:
        """
        Create a new simulation configuration.

        Args:
            db: Database session
            module_id: ID of the module this configuration belongs to
            name: Name of the simulation configuration
            environment_type: Type of simulation environment (gazebo, unity, isaac_sim, custom)
            config_file_path: Path to config file (optional)
            robot_model: URDF or model reference (optional)
            sensors_config: JSON string for sensor configuration (optional)
            physics_config: JSON string for physics parameters (optional)

        Returns:
            Created SimulationConfig object
        """
        # Validate inputs
        if not SimulationConfig.validate_name(name):
            raise handle_validation_error(f"Invalid simulation config name: {name}. Name must be 1-200 characters.")

        if config_file_path and not SimulationConfig.validate_config_path(config_file_path):
            raise handle_validation_error(f"Invalid config file path: {config_file_path}. Path must be under 500 characters.")

        if robot_model and not SimulationConfig.validate_robot_model(robot_model):
            raise handle_validation_error(f"Invalid robot model: {robot_model}. Model reference must be under 500 characters.")

        if sensors_config and not SimulationConfig.validate_json_config(sensors_config):
            raise handle_validation_error("Invalid sensors configuration JSON format.")

        if physics_config and not SimulationConfig.validate_json_config(physics_config):
            raise handle_validation_error("Invalid physics configuration JSON format.")

        # Validate environment type
        try:
            env_type_enum = EnvironmentType(environment_type.lower())
        except ValueError:
            raise handle_validation_error(f"Invalid environment type: {environment_type}. Must be one of {[e.value for e in EnvironmentType]}")

        # Verify module exists
        module = db.query(Module).filter(Module.id == module_id).first()
        if not module:
            raise handle_not_found("module", module_id)

        # Create simulation config object
        sim_config = SimulationConfig(
            module_id=module_id,
            name=name,
            environment_type=env_type_enum,
            config_file_path=config_file_path,
            robot_model=robot_model,
            sensors_config=sensors_config,
            physics_config=physics_config
        )

        try:
            db.add(sim_config)
            db.commit()
            db.refresh(sim_config)
            logger.info(f"Simulation config created successfully: {sim_config.id}")
            return sim_config
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error creating simulation config: {e}")
            raise handle_validation_error("Simulation config creation failed due to a database constraint violation.")

    @staticmethod
    def get_simulation_config_by_id(db: Session, config_id: str) -> Optional[SimulationConfig]:
        """
        Retrieve a simulation configuration by its ID.

        Args:
            db: Database session
            config_id: ID of the simulation config to retrieve

        Returns:
            SimulationConfig object if found, None otherwise
        """
        sim_config = db.query(SimulationConfig).filter(SimulationConfig.id == config_id).first()
        if not sim_config:
            logger.warning(f"Simulation config not found: {config_id}")
            return None
        return sim_config

    @staticmethod
    def get_simulation_config_by_id_or_404(db: Session, config_id: str, request_id: Optional[str] = None) -> SimulationConfig:
        """
        Retrieve a simulation configuration by its ID or raise a 404 error.

        Args:
            db: Database session
            config_id: ID of the simulation config to retrieve
            request_id: Optional request identifier

        Returns:
            SimulationConfig object if found

        Raises:
            HTTPException with 404 status if config not found
        """
        sim_config = SimulationConfigService.get_simulation_config_by_id(db, config_id)
        if not sim_config:
            raise handle_not_found("simulation_config", config_id, request_id)
        return sim_config

    @staticmethod
    def get_simulation_configs_by_module(db: Session, module_id: str, skip: int = 0, limit: int = 100) -> List[SimulationConfig]:
        """
        Retrieve all simulation configurations for a specific module.

        Args:
            db: Database session
            module_id: ID of the module
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of SimulationConfig objects
        """
        sim_configs = (
            db.query(SimulationConfig)
            .filter(SimulationConfig.module_id == module_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
        return sim_configs

    @staticmethod
    def get_simulation_configs_by_environment_type(db: Session, env_type: str, skip: int = 0, limit: int = 100) -> List[SimulationConfig]:
        """
        Retrieve all simulation configurations of a specific environment type.

        Args:
            db: Database session
            env_type: Type of environment to filter by
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of SimulationConfig objects
        """
        try:
            env_type_enum = EnvironmentType(env_type.lower())
            sim_configs = (
                db.query(SimulationConfig)
                .filter(SimulationConfig.environment_type == env_type_enum)
                .offset(skip)
                .limit(limit)
                .all()
            )
            return sim_configs
        except ValueError:
            raise handle_validation_error(f"Invalid environment type: {env_type}. Must be one of {[e.value for e in EnvironmentType]}")

    @staticmethod
    def get_simulation_configs_by_course(db: Session, course_id: str, skip: int = 0, limit: int = 100) -> List[SimulationConfig]:
        """
        Retrieve all simulation configurations for a specific course (through modules).

        Args:
            db: Database session
            course_id: ID of the course
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of SimulationConfig objects
        """
        sim_configs = (
            db.query(SimulationConfig)
            .join(Module)
            .filter(Module.course_id == course_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
        return sim_configs

    @staticmethod
    def update_simulation_config(
        db: Session,
        config_id: str,
        name: Optional[str] = None,
        environment_type: Optional[str] = None,
        config_file_path: Optional[str] = None,
        robot_model: Optional[str] = None,
        sensors_config: Optional[str] = None,
        physics_config: Optional[str] = None
    ) -> Optional[SimulationConfig]:
        """
        Update an existing simulation configuration.

        Args:
            db: Database session
            config_id: ID of the config to update
            name: New name (optional)
            environment_type: New environment type (optional)
            config_file_path: New config file path (optional)
            robot_model: New robot model (optional)
            sensors_config: New sensors configuration (optional)
            physics_config: New physics configuration (optional)

        Returns:
            Updated SimulationConfig object if successful, None if config not found
        """
        sim_config = SimulationConfigService.get_simulation_config_by_id(db, config_id)
        if not sim_config:
            return None

        # Update fields if provided
        if name is not None:
            if not SimulationConfig.validate_name(name):
                raise handle_validation_error(f"Invalid simulation config name: {name}. Name must be 1-200 characters.")
            sim_config.name = name

        if environment_type is not None:
            try:
                env_type_enum = EnvironmentType(environment_type.lower())
                sim_config.environment_type = env_type_enum
            except ValueError:
                raise handle_validation_error(f"Invalid environment type: {environment_type}. Must be one of {[e.value for e in EnvironmentType]}")

        if config_file_path is not None:
            if config_file_path and not SimulationConfig.validate_config_path(config_file_path):
                raise handle_validation_error(f"Invalid config file path: {config_file_path}. Path must be under 500 characters.")
            sim_config.config_file_path = config_file_path

        if robot_model is not None:
            if robot_model and not SimulationConfig.validate_robot_model(robot_model):
                raise handle_validation_error(f"Invalid robot model: {robot_model}. Model reference must be under 500 characters.")
            sim_config.robot_model = robot_model

        if sensors_config is not None:
            if sensors_config and not SimulationConfig.validate_json_config(sensors_config):
                raise handle_validation_error("Invalid sensors configuration JSON format.")
            sim_config.sensors_config = sensors_config

        if physics_config is not None:
            if physics_config and not SimulationConfig.validate_json_config(physics_config):
                raise handle_validation_error("Invalid physics configuration JSON format.")
            sim_config.physics_config = physics_config

        # Update the timestamp
        sim_config.updated_at = func.now()

        try:
            db.commit()
            db.refresh(sim_config)
            logger.info(f"Simulation config updated successfully: {sim_config.id}")
            return sim_config
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error updating simulation config: {e}")
            raise handle_validation_error("Simulation config update failed due to a database constraint violation.")

    @staticmethod
    def delete_simulation_config(db: Session, config_id: str) -> bool:
        """
        Delete a simulation configuration by its ID.

        Args:
            db: Database session
            config_id: ID of the config to delete

        Returns:
            True if config was deleted, False if config was not found
        """
        sim_config = SimulationConfigService.get_simulation_config_by_id(db, config_id)
        if not sim_config:
            return False

        try:
            db.delete(sim_config)
            db.commit()
            logger.info(f"Simulation config deleted successfully: {config_id}")
            return True
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error deleting simulation config: {e}")
            raise handle_validation_error("Simulation config deletion failed due to existing dependencies.")

    @staticmethod
    def get_simulation_config_with_module_info(db: Session, config_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a simulation config with its related module information.

        Args:
            db: Database session
            config_id: ID of the config

        Returns:
            Dictionary with config and module information
        """
        sim_config = SimulationConfigService.get_simulation_config_by_id(db, config_id)
        if not sim_config:
            return None

        module = db.query(Module).filter(Module.id == sim_config.module_id).first()

        return {
            "simulation_config": sim_config.to_dict(),
            "module": module.to_dict() if module else None
        }

    @staticmethod
    def get_simulation_configs_with_course_info(db: Session, course_id: str, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get all simulation configs for a course with related course and module information.

        Args:
            db: Database session
            course_id: ID of the course
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of dictionaries with config, module, and course information
        """
        # Get configs with related module and course info
        config_data = (
            db.query(SimulationConfig, Module, Course)
            .join(Module, SimulationConfig.module_id == Module.id)
            .join(Course, Module.course_id == Course.id)
            .filter(Course.id == course_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

        result = []
        for sim_config, module, course in config_data:
            result.append({
                "simulation_config": sim_config.to_dict(),
                "module": module.to_dict(),
                "course": course.to_dict()
            })

        return result

    @staticmethod
    def get_simulation_config_statistics(db: Session, config_id: str) -> Dict[str, Any]:
        """
        Get comprehensive statistics for a simulation configuration.

        Args:
            db: Database session
            config_id: ID of the config

        Returns:
            Dictionary with config statistics
        """
        sim_config = SimulationConfigService.get_simulation_config_by_id_or_404(db, config_id)

        # Get related module information
        module = db.query(Module).filter(Module.id == sim_config.module_id).first()
        course = db.query(Course).join(Module).filter(Module.id == sim_config.module_id).first()

        stats = {
            "config_id": sim_config.id,
            "name": sim_config.name,
            "environment_type": sim_config.environment_type.value,
            "config_file_path": sim_config.config_file_path,
            "robot_model": sim_config.robot_model,
            "sensors_config_available": sim_config.sensors_config is not None,
            "physics_config_available": sim_config.physics_config is not None,
            "created_at": sim_config.created_at.isoformat() if sim_config.created_at else None,
            "updated_at": sim_config.updated_at.isoformat() if sim_config.updated_at else None,
            "module": {
                "id": module.id,
                "title": module.title
            } if module else None,
            "course": {
                "id": course.id,
                "title": course.title
            } if course else None
        }

        return stats

    @staticmethod
    def search_simulation_configs(db: Session, search_term: str, skip: int = 0, limit: int = 100) -> List[SimulationConfig]:
        """
        Search for simulation configs by name.

        Args:
            db: Database session
            search_term: Term to search for
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of SimulationConfig objects matching the search term
        """
        sim_configs = (
            db.query(SimulationConfig)
            .filter(SimulationConfig.name.ilike(f"%{search_term}%"))
            .offset(skip)
            .limit(limit)
            .all()
        )
        return sim_configs

    @staticmethod
    def get_environment_type_distribution(db: Session) -> Dict[str, int]:
        """
        Get the distribution of simulation configs by environment type.

        Args:
            db: Database session

        Returns:
            Dictionary with environment type counts
        """
        types = db.query(SimulationConfig.environment_type, func.count(SimulationConfig.id)).group_by(SimulationConfig.environment_type).all()

        distribution = {}
        for env_type, count in types:
            distribution[env_type.value] = count

        return distribution

    @staticmethod
    def get_simulation_configs_by_multiple_criteria(
        db: Session,
        module_id: Optional[str] = None,
        environment_type: Optional[str] = None,
        robot_model: Optional[str] = None,
        search_term: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[SimulationConfig]:
        """
        Get simulation configs with multiple filter criteria.

        Args:
            db: Database session
            module_id: Module ID to filter by (optional)
            environment_type: Environment type to filter by (optional)
            robot_model: Robot model to filter by (optional)
            search_term: Term to search for in name (optional)
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of SimulationConfig objects
        """
        query = db.query(SimulationConfig)

        if module_id:
            query = query.filter(SimulationConfig.module_id == module_id)

        if environment_type:
            try:
                env_type_enum = EnvironmentType(environment_type.lower())
                query = query.filter(SimulationConfig.environment_type == env_type_enum)
            except ValueError:
                raise handle_validation_error(f"Invalid environment type: {environment_type}. Must be one of {[e.value for e in EnvironmentType]}")

        if robot_model:
            query = query.filter(SimulationConfig.robot_model.ilike(f"%{robot_model}%"))

        if search_term:
            query = query.filter(SimulationConfig.name.ilike(f"%{search_term}%"))

        sim_configs = query.offset(skip).limit(limit).all()
        return sim_configs

    @staticmethod
    def get_simulation_configs_by_module_and_env_type(db: Session, module_id: str, env_type: str) -> List[SimulationConfig]:
        """
        Get simulation configs for a specific module and environment type.

        Args:
            db: Database session
            module_id: ID of the module
            env_type: Environment type to filter by

        Returns:
            List of SimulationConfig objects
        """
        try:
            env_type_enum = EnvironmentType(env_type.lower())
            sim_configs = (
                db.query(SimulationConfig)
                .filter(and_(
                    SimulationConfig.module_id == module_id,
                    SimulationConfig.environment_type == env_type_enum
                ))
                .all()
            )
            return sim_configs
        except ValueError:
            raise handle_validation_error(f"Invalid environment type: {env_type}. Must be one of {[e.value for e in EnvironmentType]}")


# Example usage and testing
if __name__ == "__main__":
    print("SimulationConfig Service initialized")
    # This would typically be tested through the API layer