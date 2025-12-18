"""
Module service for the AI Robotics Course Platform.

This module provides business logic for managing course modules, including
creation, retrieval, updating, and deletion of module entities.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import and_, or_, func
from backend.src.models.module import Module, ModuleType
from backend.src.models.course import Course
from backend.src.models.lesson import Lesson
from backend.src.models.activity import Activity
from backend.src.models.assessment import Assessment
from backend.src.models.simulation_config import SimulationConfig
from backend.src.api.helpers import handle_validation_error, handle_not_found
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ModuleService:
    """Service class for handling module-related business logic."""

    @staticmethod
    def create_module(
        db: Session,
        course_id: str,
        title: str,
        description: str,
        order: int,
        duration: int,
        prerequisites: Optional[str] = None
    ) -> Module:
        """
        Create a new module.

        Args:
            db: Database session
            course_id: ID of the course this module belongs to
            title: Module title
            description: Module description
            order: Order of the module in the course
            duration: Module duration in hours
            prerequisites: JSON string of prerequisite module IDs

        Returns:
            Created Module object
        """
        # Validate inputs
        if not Module.validate_title(title):
            raise handle_validation_error(f"Invalid module title: {title}. Title must be 3-100 characters.")

        if not Module.validate_description(description):
            raise handle_validation_error("Module description is required.")

        if not Module.validate_order(order):
            raise handle_validation_error(f"Invalid module order: {order}. Order must be non-negative.")

        if not Module.validate_duration(duration):
            raise handle_validation_error(f"Invalid module duration: {duration}. Duration must be positive.")

        # Verify course exists
        course = db.query(Course).filter(Course.id == course_id).first()
        if not course:
            raise handle_not_found("course", course_id)

        # Check if order is unique within the course
        existing_module = (
            db.query(Module)
            .filter(and_(Module.course_id == course_id, Module.order == order))
            .first()
        )
        if existing_module:
            raise handle_validation_error(f"Module order {order} already exists in course {course_id}")

        # Create module object
        module = Module(
            course_id=course_id,
            title=title,
            description=description,
            order=order,
            duration=duration,
            prerequisites=prerequisites
        )

        try:
            db.add(module)
            db.commit()
            db.refresh(module)
            logger.info(f"Module created successfully: {module.id}")
            return module
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error creating module: {e}")
            raise handle_validation_error("Module creation failed due to a database constraint violation.")

    @staticmethod
    def get_module_by_id(db: Session, module_id: str) -> Optional[Module]:
        """
        Retrieve a module by its ID.

        Args:
            db: Database session
            module_id: ID of the module to retrieve

        Returns:
            Module object if found, None otherwise
        """
        module = db.query(Module).filter(Module.id == module_id).first()
        if not module:
            logger.warning(f"Module not found: {module_id}")
            return None
        return module

    @staticmethod
    def get_module_by_id_or_404(db: Session, module_id: str, request_id: Optional[str] = None) -> Module:
        """
        Retrieve a module by its ID or raise a 404 error.

        Args:
            db: Database session
            module_id: ID of the module to retrieve
            request_id: Optional request identifier

        Returns:
            Module object if found

        Raises:
            HTTPException with 404 status if module not found
        """
        module = ModuleService.get_module_by_id(db, module_id)
        if not module:
            raise handle_not_found("module", module_id, request_id)
        return module

    @staticmethod
    def get_modules_by_course(db: Session, course_id: str, skip: int = 0, limit: int = 100) -> List[Module]:
        """
        Retrieve all modules for a specific course.

        Args:
            db: Database session
            course_id: ID of the course
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Module objects
        """
        modules = (
            db.query(Module)
            .filter(Module.course_id == course_id)
            .order_by(Module.order)
            .offset(skip)
            .limit(limit)
            .all()
        )
        return modules

    @staticmethod
    def update_module(
        db: Session,
        module_id: str,
        title: Optional[str] = None,
        description: Optional[str] = None,
        order: Optional[int] = None,
        duration: Optional[int] = None,
        prerequisites: Optional[str] = None
    ) -> Optional[Module]:
        """
        Update an existing module.

        Args:
            db: Database session
            module_id: ID of the module to update
            title: New module title (optional)
            description: New module description (optional)
            order: New module order (optional)
            duration: New module duration (optional)
            prerequisites: New prerequisites (optional)

        Returns:
            Updated Module object if successful, None if module not found
        """
        module = ModuleService.get_module_by_id(db, module_id)
        if not module:
            return None

        # Update fields if provided
        if title is not None:
            if not Module.validate_title(title):
                raise handle_validation_error(f"Invalid module title: {title}. Title must be 3-100 characters.")
            module.title = title

        if description is not None:
            if not Module.validate_description(description):
                raise handle_validation_error("Module description is required.")
            module.description = description

        if order is not None:
            if not Module.validate_order(order):
                raise handle_validation_error(f"Invalid module order: {order}. Order must be non-negative.")

            # Check if new order is unique within the course
            existing_module = (
                db.query(Module)
                .filter(and_(Module.course_id == module.course_id, Module.order == order, Module.id != module_id))
                .first()
            )
            if existing_module:
                raise handle_validation_error(f"Module order {order} already exists in course {module.course_id}")

            module.order = order

        if duration is not None:
            if not Module.validate_duration(duration):
                raise handle_validation_error(f"Invalid module duration: {duration}. Duration must be positive.")
            module.duration = duration

        if prerequisites is not None:
            module.prerequisites = prerequisites

        # Update the timestamp
        module.updated_at = func.now()

        try:
            db.commit()
            db.refresh(module)
            logger.info(f"Module updated successfully: {module.id}")
            return module
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error updating module: {e}")
            raise handle_validation_error("Module update failed due to a database constraint violation.")

    @staticmethod
    def delete_module(db: Session, module_id: str) -> bool:
        """
        Delete a module by its ID.

        Args:
            db: Database session
            module_id: ID of the module to delete

        Returns:
            True if module was deleted, False if module was not found
        """
        module = ModuleService.get_module_by_id(db, module_id)
        if not module:
            return False

        try:
            db.delete(module)
            db.commit()
            logger.info(f"Module deleted successfully: {module_id}")
            return True
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error deleting module: {e}")
            raise handle_validation_error("Module deletion failed due to existing dependencies.")

    @staticmethod
    def get_module_lessons(db: Session, module_id: str) -> List[Lesson]:
        """
        Get all lessons associated with a module.

        Args:
            db: Database session
            module_id: ID of the module

        Returns:
            List of Lesson objects
        """
        lessons = db.query(Lesson).filter(Lesson.module_id == module_id).all()
        return lessons

    @staticmethod
    def get_module_activities(db: Session, module_id: str) -> List[Activity]:
        """
        Get all activities associated with a module (through lessons).

        Args:
            db: Database session
            module_id: ID of the module

        Returns:
            List of Activity objects
        """
        activities = (
            db.query(Activity)
            .join(Lesson)
            .filter(Lesson.module_id == module_id)
            .all()
        )
        return activities

    @staticmethod
    def get_module_assessments(db: Session, module_id: str) -> List[Assessment]:
        """
        Get all assessments associated with a module (through lessons).

        Args:
            db: Database session
            module_id: ID of the module

        Returns:
            List of Assessment objects
        """
        assessments = (
            db.query(Assessment)
            .join(Lesson)
            .filter(Lesson.module_id == module_id)
            .all()
        )
        return assessments

    @staticmethod
    def get_module_simulation_configs(db: Session, module_id: str) -> List[SimulationConfig]:
        """
        Get all simulation configurations associated with a module.

        Args:
            db: Database session
            module_id: ID of the module

        Returns:
            List of SimulationConfig objects
        """
        configs = db.query(SimulationConfig).filter(SimulationConfig.module_id == module_id).all()
        return configs

    @staticmethod
    def reorder_modules(db: Session, course_id: str, module_order: List[Dict[str, Any]]) -> bool:
        """
        Reorder modules within a course.

        Args:
            db: Database session
            course_id: ID of the course
            module_order: List of dicts with module_id and new_order

        Returns:
            True if reordering was successful
        """
        # Validate that all modules belong to the course
        for item in module_order:
            module_id = item['module_id']
            module = db.query(Module).filter(
                and_(Module.id == module_id, Module.course_id == course_id)
            ).first()
            if not module:
                raise handle_validation_error(f"Module {module_id} does not belong to course {course_id}")

        # Update the order for each module
        for item in module_order:
            module_id = item['module_id']
            new_order = item['order']

            module = db.query(Module).filter(Module.id == module_id).first()
            module.order = new_order

        try:
            db.commit()
            logger.info(f"Modules reordered successfully for course: {course_id}")
            return True
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error reordering modules: {e}")
            raise handle_validation_error("Module reordering failed.")

    @staticmethod
    def get_module_progress_stats(db: Session, module_id: str) -> Dict[str, Any]:
        """
        Get progress statistics for a module.

        Args:
            db: Database session
            module_id: ID of the module

        Returns:
            Dictionary with progress statistics
        """
        from backend.src.models.progress import Progress, ProgressType

        # Get all progress records for this module
        progress_records = (
            db.query(Progress)
            .filter(Progress.module_id == module_id)
            .all()
        )

        if not progress_records:
            return {
                "total_progress_records": 0,
                "average_completion": 0.0,
                "completed_count": 0,
                "in_progress_count": 0
            }

        total_progress = sum([pr.completion_percentage for pr in progress_records])
        avg_completion = total_progress / len(progress_records)

        completed_count = sum(1 for pr in progress_records if pr.completion_percentage == 100.0)
        in_progress_count = sum(1 for pr in progress_records if 0 < pr.completion_percentage < 100.0)

        stats = {
            "total_progress_records": len(progress_records),
            "average_completion": round(avg_completion, 2),
            "completed_count": completed_count,
            "in_progress_count": in_progress_count
        }

        return stats

    @staticmethod
    def get_modules_by_type(db: Session, module_type: str, skip: int = 0, limit: int = 100) -> List[Module]:
        """
        Get modules filtered by type (though Module doesn't have a type field, this could be implemented
        based on title or other criteria).

        Args:
            db: Database session
            module_type: Type to filter by
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Module objects
        """
        # For now, we'll search by title since the Module model doesn't have a type field
        # This could be extended to use a type field if added to the model
        modules = (
            db.query(Module)
            .filter(Module.title.ilike(f"%{module_type}%"))
            .offset(skip)
            .limit(limit)
            .all()
        )
        return modules

    @staticmethod
    def validate_prerequisites(db: Session, module_id: str, prerequisites: Optional[str]) -> bool:
        """
        Validate that the prerequisites are valid module IDs within the same course.

        Args:
            db: Database session
            module_id: ID of the module being validated
            prerequisites: JSON string of prerequisite module IDs

        Returns:
            True if prerequisites are valid
        """
        if not prerequisites:
            return True

        import json
        try:
            prereq_list = json.loads(prerequisites)
            if not isinstance(prereq_list, list):
                return False

            # Get the course this module belongs to
            module = ModuleService.get_module_by_id(db, module_id)
            if not module:
                return False

            # Check that all prerequisite modules exist and belong to the same course
            for prereq_id in prereq_list:
                prereq_module = db.query(Module).filter(Module.id == prereq_id).first()
                if not prereq_module or prereq_module.course_id != module.course_id:
                    return False

            return True
        except json.JSONDecodeError:
            return False


# Example usage and testing
if __name__ == "__main__":
    print("Module Service initialized")
    # This would typically be tested through the API layer