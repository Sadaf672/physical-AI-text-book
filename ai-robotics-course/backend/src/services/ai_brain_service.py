"""
AIBrain service for the AI Robotics Course Platform.

This module provides business logic for managing AI models and brains, including
creation, retrieval, updating, and deletion of AI brain entities.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import and_, or_, func
from backend.src.models.ai_brain import AIBrain, AIModelType, AIFramework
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


class AIBrainService:
    """Service class for handling AI brain-related business logic."""

    @staticmethod
    def create_ai_brain(
        db: Session,
        name: str,
        model_type: str,
        framework: str,
        model_path: str,
        input_format: str,
        output_format: str,
        parameters: Optional[str] = None
    ) -> AIBrain:
        """
        Create a new AI brain/model.

        Args:
            db: Database session
            name: Name of the AI model
            model_type: Type of AI model (whisper, llm, vla, custom)
            framework: Framework used (pytorch, tensorflow, tensorflow_lite)
            model_path: Path to the model file
            input_format: Description of input format
            output_format: Description of output format
            parameters: JSON string with model-specific parameters (optional)

        Returns:
            Created AIBrain object
        """
        # Validate inputs
        if not AIBrain.validate_name(name):
            raise handle_validation_error(f"Invalid AI model name: {name}. Name must be 1-200 characters.")

        if not AIBrain.validate_model_path(model_path):
            raise handle_validation_error(f"Invalid model path: {model_path}. Path must be under 500 characters.")

        if not AIBrain.validate_formats(input_format, output_format):
            raise handle_validation_error("Invalid input or output format. Both are required and must be under 500 characters.")

        if parameters and not AIBrain.validate_parameters(parameters):
            raise handle_validation_error("Invalid parameters JSON format.")

        # Validate model type
        try:
            model_type_enum = AIModelType(model_type.lower())
        except ValueError:
            raise handle_validation_error(f"Invalid model type: {model_type}. Must be one of {[e.value for e in AIModelType]}")

        # Validate framework
        try:
            framework_enum = AIFramework(framework.lower())
        except ValueError:
            raise handle_validation_error(f"Invalid framework: {framework}. Must be one of {[e.value for e in AIFramework]}")

        # Create AI brain object
        ai_brain = AIBrain(
            name=name,
            model_type=model_type_enum,
            framework=framework_enum,
            model_path=model_path,
            input_format=input_format,
            output_format=output_format,
            parameters=parameters
        )

        try:
            db.add(ai_brain)
            db.commit()
            db.refresh(ai_brain)
            logger.info(f"AI brain created successfully: {ai_brain.id}")
            return ai_brain
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error creating AI brain: {e}")
            raise handle_validation_error("AI brain creation failed due to a database constraint violation.")

    @staticmethod
    def get_ai_brain_by_id(db: Session, ai_brain_id: str) -> Optional[AIBrain]:
        """
        Retrieve an AI brain by its ID.

        Args:
            db: Database session
            ai_brain_id: ID of the AI brain to retrieve

        Returns:
            AIBrain object if found, None otherwise
        """
        ai_brain = db.query(AIBrain).filter(AIBrain.id == ai_brain_id).first()
        if not ai_brain:
            logger.warning(f"AI brain not found: {ai_brain_id}")
            return None
        return ai_brain

    @staticmethod
    def get_ai_brain_by_id_or_404(db: Session, ai_brain_id: str, request_id: Optional[str] = None) -> AIBrain:
        """
        Retrieve an AI brain by its ID or raise a 404 error.

        Args:
            db: Database session
            ai_brain_id: ID of the AI brain to retrieve
            request_id: Optional request identifier

        Returns:
            AIBrain object if found

        Raises:
            HTTPException with 404 status if AI brain not found
        """
        ai_brain = AIBrainService.get_ai_brain_by_id(db, ai_brain_id)
        if not ai_brain:
            raise handle_not_found("ai_brain", ai_brain_id, request_id)
        return ai_brain

    @staticmethod
    def get_ai_brains_by_type(db: Session, model_type: str, skip: int = 0, limit: int = 100) -> List[AIBrain]:
        """
        Retrieve all AI brains of a specific type.

        Args:
            db: Database session
            model_type: Type of AI model to filter by
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of AIBrain objects
        """
        try:
            model_type_enum = AIModelType(model_type.lower())
            ai_brains = (
                db.query(AIBrain)
                .filter(AIBrain.model_type == model_type_enum)
                .offset(skip)
                .limit(limit)
                .all()
            )
            return ai_brains
        except ValueError:
            raise handle_validation_error(f"Invalid model type: {model_type}. Must be one of {[e.value for e in AIModelType]}")

    @staticmethod
    def get_ai_brains_by_framework(db: Session, framework: str, skip: int = 0, limit: int = 100) -> List[AIBrain]:
        """
        Retrieve all AI brains using a specific framework.

        Args:
            db: Database session
            framework: Framework to filter by
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of AIBrain objects
        """
        try:
            framework_enum = AIFramework(framework.lower())
            ai_brains = (
                db.query(AIBrain)
                .filter(AIBrain.framework == framework_enum)
                .offset(skip)
                .limit(limit)
                .all()
            )
            return ai_brains
        except ValueError:
            raise handle_validation_error(f"Invalid framework: {framework}. Must be one of {[e.value for e in AIFramework]}")

    @staticmethod
    def update_ai_brain(
        db: Session,
        ai_brain_id: str,
        name: Optional[str] = None,
        model_type: Optional[str] = None,
        framework: Optional[str] = None,
        model_path: Optional[str] = None,
        input_format: Optional[str] = None,
        output_format: Optional[str] = None,
        parameters: Optional[str] = None
    ) -> Optional[AIBrain]:
        """
        Update an existing AI brain.

        Args:
            db: Database session
            ai_brain_id: ID of the AI brain to update
            name: New name (optional)
            model_type: New model type (optional)
            framework: New framework (optional)
            model_path: New model path (optional)
            input_format: New input format (optional)
            output_format: New output format (optional)
            parameters: New parameters (optional)

        Returns:
            Updated AIBrain object if successful, None if AI brain not found
        """
        ai_brain = AIBrainService.get_ai_brain_by_id(db, ai_brain_id)
        if not ai_brain:
            return None

        # Update fields if provided
        if name is not None:
            if not AIBrain.validate_name(name):
                raise handle_validation_error(f"Invalid AI model name: {name}. Name must be 1-200 characters.")
            ai_brain.name = name

        if model_type is not None:
            try:
                model_type_enum = AIModelType(model_type.lower())
                ai_brain.model_type = model_type_enum
            except ValueError:
                raise handle_validation_error(f"Invalid model type: {model_type}. Must be one of {[e.value for e in AIModelType]}")

        if framework is not None:
            try:
                framework_enum = AIFramework(framework.lower())
                ai_brain.framework = framework_enum
            except ValueError:
                raise handle_validation_error(f"Invalid framework: {framework}. Must be one of {[e.value for e in AIFramework]}")

        if model_path is not None:
            if not AIBrain.validate_model_path(model_path):
                raise handle_validation_error(f"Invalid model path: {model_path}. Path must be under 500 characters.")
            ai_brain.model_path = model_path

        if input_format is not None or output_format is not None:
            # Use existing values if only one is provided
            new_input_format = input_format if input_format is not None else ai_brain.input_format
            new_output_format = output_format if output_format is not None else ai_brain.output_format

            if not AIBrain.validate_formats(new_input_format, new_output_format):
                raise handle_validation_error("Invalid input or output format. Both are required and must be under 500 characters.")

            ai_brain.input_format = new_input_format
            ai_brain.output_format = new_output_format

        if parameters is not None:
            if parameters and not AIBrain.validate_parameters(parameters):
                raise handle_validation_error("Invalid parameters JSON format.")
            ai_brain.parameters = parameters

        # Update the timestamp
        ai_brain.updated_at = func.now()

        try:
            db.commit()
            db.refresh(ai_brain)
            logger.info(f"AI brain updated successfully: {ai_brain.id}")
            return ai_brain
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error updating AI brain: {e}")
            raise handle_validation_error("AI brain update failed due to a database constraint violation.")

    @staticmethod
    def delete_ai_brain(db: Session, ai_brain_id: str) -> bool:
        """
        Delete an AI brain by its ID.

        Args:
            db: Database session
            ai_brain_id: ID of the AI brain to delete

        Returns:
            True if AI brain was deleted, False if AI brain was not found
        """
        ai_brain = AIBrainService.get_ai_brain_by_id(db, ai_brain_id)
        if not ai_brain:
            return False

        try:
            db.delete(ai_brain)
            db.commit()
            logger.info(f"AI brain deleted successfully: {ai_brain_id}")
            return True
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error deleting AI brain: {e}")
            raise handle_validation_error("AI brain deletion failed due to existing dependencies.")

    @staticmethod
    def get_ai_brain_statistics(db: Session, ai_brain_id: str) -> Dict[str, Any]:
        """
        Get comprehensive statistics for an AI brain.

        Args:
            db: Database session
            ai_brain_id: ID of the AI brain

        Returns:
            Dictionary with AI brain statistics
        """
        ai_brain = AIBrainService.get_ai_brain_by_id_or_404(db, ai_brain_id)

        # In a real implementation, we would count how many robotics projects are using this AI model
        # For now, we'll return basic information
        stats = {
            "ai_brain_id": ai_brain.id,
            "name": ai_brain.name,
            "model_type": ai_brain.model_type.value,
            "framework": ai_brain.framework.value,
            "model_path": ai_brain.model_path,
            "input_format": ai_brain.input_format,
            "output_format": ai_brain.output_format,
            "parameters_available": ai_brain.parameters is not None,
            "created_at": ai_brain.created_at.isoformat() if ai_brain.created_at else None,
            "updated_at": ai_brain.updated_at.isoformat() if ai_brain.updated_at else None
        }

        return stats

    @staticmethod
    def search_ai_brains(db: Session, search_term: str, skip: int = 0, limit: int = 100) -> List[AIBrain]:
        """
        Search for AI brains by name.

        Args:
            db: Database session
            search_term: Term to search for
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of AIBrain objects matching the search term
        """
        ai_brains = (
            db.query(AIBrain)
            .filter(AIBrain.name.ilike(f"%{search_term}%"))
            .offset(skip)
            .limit(limit)
            .all()
        )
        return ai_brains

    @staticmethod
    def get_ai_brains_with_usage_count(db: Session, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get AI brains with their usage counts in robotics projects.

        Args:
            db: Database session
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of dictionaries with AI brain data and usage count
        """
        # In a real implementation, we would join with robotics projects that reference AI models
        # For now, we'll return the basic AI brain information
        ai_brains = (
            db.query(AIBrain)
            .offset(skip)
            .limit(limit)
            .all()
        )

        result = []
        for ai_brain in ai_brains:
            result.append({
                "ai_brain": ai_brain.to_dict(),
                "usage_count": 0  # Placeholder - would come from actual usage tracking
            })

        return result

    @staticmethod
    def get_ai_brains_by_multiple_criteria(
        db: Session,
        model_type: Optional[str] = None,
        framework: Optional[str] = None,
        search_term: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[AIBrain]:
        """
        Get AI brains with multiple filter criteria.

        Args:
            db: Database session
            model_type: Type of AI model to filter by (optional)
            framework: Framework to filter by (optional)
            search_term: Term to search for in name (optional)
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of AIBrain objects
        """
        query = db.query(AIBrain)

        if model_type:
            try:
                model_type_enum = AIModelType(model_type.lower())
                query = query.filter(AIBrain.model_type == model_type_enum)
            except ValueError:
                raise handle_validation_error(f"Invalid model type: {model_type}. Must be one of {[e.value for e in AIModelType]}")

        if framework:
            try:
                framework_enum = AIFramework(framework.lower())
                query = query.filter(AIBrain.framework == framework_enum)
            except ValueError:
                raise handle_validation_error(f"Invalid framework: {framework}. Must be one of {[e.value for e in AIFramework]}")

        if search_term:
            query = query.filter(AIBrain.name.ilike(f"%{search_term}%"))

        ai_brains = query.offset(skip).limit(limit).all()
        return ai_brains

    @staticmethod
    def get_related_robotics_projects(db: Session, ai_brain_id: str) -> List[RoboticsProject]:
        """
        Get all robotics projects that use this AI brain/model.

        Note: This is a placeholder implementation as the actual relationship
        between AIBrain and RoboticsProject would need to be defined in the schema.

        Args:
            db: Database session
            ai_brain_id: ID of the AI brain

        Returns:
            List of RoboticsProject objects
        """
        # In a real implementation, this would return projects that reference this AI model
        # For now, returning an empty list
        return []

    @staticmethod
    def validate_ai_model_compatibility(
        db: Session,
        ai_brain_id: str,
        project_type: Optional[str] = None,
        required_framework: Optional[str] = None
    ) -> bool:
        """
        Validate if an AI model is compatible with certain requirements.

        Args:
            db: Database session
            ai_brain_id: ID of the AI brain to validate
            project_type: Required project type (optional)
            required_framework: Required framework (optional)

        Returns:
            True if compatible, False otherwise
        """
        ai_brain = AIBrainService.get_ai_brain_by_id_or_404(db, ai_brain_id)

        if required_framework:
            try:
                required_framework_enum = AIFramework(required_framework.lower())
                if ai_brain.framework != required_framework_enum:
                    return False
            except ValueError:
                raise handle_validation_error(f"Invalid framework: {required_framework}. Must be one of {[e.value for e in AIFramework]}")

        if project_type:
            # In a real implementation, we would validate if the AI model type is compatible
            # with the project type (e.g., VLA models for vision-language-action projects)
            # For now, just returning True
            pass

        return True

    @staticmethod
    def get_framework_distribution(db: Session) -> Dict[str, int]:
        """
        Get the distribution of AI models by framework.

        Args:
            db: Database session

        Returns:
            Dictionary with framework counts
        """
        frameworks = db.query(AIBrain.framework, func.count(AIBrain.id)).group_by(AIBrain.framework).all()

        distribution = {}
        for framework, count in frameworks:
            distribution[framework.value] = count

        return distribution

    @staticmethod
    def get_model_type_distribution(db: Session) -> Dict[str, int]:
        """
        Get the distribution of AI models by type.

        Args:
            db: Database session

        Returns:
            Dictionary with model type counts
        """
        types = db.query(AIBrain.model_type, func.count(AIBrain.id)).group_by(AIBrain.model_type).all()

        distribution = {}
        for model_type, count in types:
            distribution[model_type.value] = count

        return distribution


# Example usage and testing
if __name__ == "__main__":
    print("AIBrain Service initialized")
    # This would typically be tested through the API layer