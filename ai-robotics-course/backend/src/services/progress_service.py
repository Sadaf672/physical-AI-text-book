"""
Progress service for the AI Robotics Course Platform.

This module provides business logic for managing student progress tracking,
including creation, retrieval, updating, and deletion of progress entities.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import and_, or_, func
from backend.src.models.progress import Progress, ProgressType, ProgressStatus
from backend.src.models.enrollment import Enrollment
from backend.src.models.module import Module
from backend.src.models.lesson import Lesson
from backend.src.models.activity import Activity
from backend.src.api.helpers import handle_validation_error, handle_not_found
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ProgressService:
    """Service class for handling progress-related business logic."""

    @staticmethod
    def create_progress(
        db: Session,
        enrollment_id: str,
        progress_type: str,
        module_id: Optional[str] = None,
        lesson_id: Optional[str] = None,
        activity_id: Optional[str] = None,
        completion_percentage: float = 0.0,
        time_spent: int = 0,
        metadata: Optional[str] = None
    ) -> Progress:
        """
        Create a new progress record.

        Args:
            db: Database session
            enrollment_id: ID of the enrollment
            progress_type: Type of progress (module, lesson, activity)
            module_id: ID of the module (if progress type is module)
            lesson_id: ID of the lesson (if progress type is lesson)
            activity_id: ID of the activity (if progress type is activity)
            completion_percentage: Completion percentage (0.0 to 100.0)
            time_spent: Time spent in seconds
            metadata: JSON string with additional progress data

        Returns:
            Created Progress object
        """
        # Validate inputs
        if not Progress.validate_completion_percentage(completion_percentage):
            raise handle_validation_error(f"Invalid completion percentage: {completion_percentage}. Must be between 0.0 and 100.0.")

        if not Progress.validate_time_spent(time_spent):
            raise handle_validation_error(f"Invalid time spent: {time_spent}. Must be non-negative.")

        # Validate progress type
        try:
            progress_type_enum = ProgressType(progress_type.lower())
        except ValueError:
            raise handle_validation_error(f"Invalid progress type: {progress_type}. Must be one of {[e.value for e in ProgressType]}")

        # Verify enrollment exists
        enrollment = db.query(Enrollment).filter(Enrollment.id == enrollment_id).first()
        if not enrollment:
            raise handle_not_found("enrollment", enrollment_id)

        # Validate that the appropriate ID is provided based on progress type
        if progress_type_enum == ProgressType.MODULE and not module_id:
            raise handle_validation_error("Module ID is required for module progress type")
        if progress_type_enum == ProgressType.LESSON and not lesson_id:
            raise handle_validation_error("Lesson ID is required for lesson progress type")
        if progress_type_enum == ProgressType.ACTIVITY and not activity_id:
            raise handle_validation_error("Activity ID is required for activity progress type")

        # Verify referenced entities exist and belong to the correct course
        if module_id:
            module = db.query(Module).filter(Module.id == module_id).first()
            if not module or module.course_id != enrollment.course_id:
                raise handle_not_found("module", module_id)
        if lesson_id:
            lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
            if not lesson or lesson.module.course_id != enrollment.course_id:
                raise handle_not_found("lesson", lesson_id)
        if activity_id:
            activity = db.query(Activity).filter(Activity.id == activity_id).first()
            if not activity or activity.lesson.module.course_id != enrollment.course_id:
                raise handle_not_found("activity", activity_id)

        # Check if a progress record already exists for this enrollment and type
        existing_progress = None
        if progress_type_enum == ProgressType.MODULE:
            existing_progress = (
                db.query(Progress)
                .filter(and_(
                    Progress.enrollment_id == enrollment_id,
                    Progress.progress_type == progress_type_enum,
                    Progress.module_id == module_id
                ))
                .first()
            )
        elif progress_type_enum == ProgressType.LESSON:
            existing_progress = (
                db.query(Progress)
                .filter(and_(
                    Progress.enrollment_id == enrollment_id,
                    Progress.progress_type == progress_type_enum,
                    Progress.lesson_id == lesson_id
                ))
                .first()
            )
        elif progress_type_enum == ProgressType.ACTIVITY:
            existing_progress = (
                db.query(Progress)
                .filter(and_(
                    Progress.enrollment_id == enrollment_id,
                    Progress.progress_type == progress_type_enum,
                    Progress.activity_id == activity_id
                ))
                .first()
            )

        if existing_progress:
            # If progress already exists, update it instead of creating a new one
            existing_progress.completion_percentage = completion_percentage
            if completion_percentage == 100.0:
                existing_progress.status = ProgressStatus.COMPLETED
            elif completion_percentage > 0.0:
                existing_progress.status = ProgressStatus.IN_PROGRESS
            else:
                existing_progress.status = ProgressStatus.NOT_STARTED
            existing_progress.time_spent = time_spent
            existing_progress.metadata = metadata
            existing_progress.last_access = func.now()
            existing_progress.updated_at = func.now()

            try:
                db.commit()
                db.refresh(existing_progress)
                logger.info(f"Progress updated successfully: {existing_progress.id}")
                return existing_progress
            except IntegrityError as e:
                db.rollback()
                logger.error(f"Error updating progress: {e}")
                raise handle_validation_error("Progress update failed due to a database constraint violation.")
        else:
            # Create new progress object
            progress = Progress(
                enrollment_id=enrollment_id,
                progress_type=progress_type_enum,
                module_id=module_id,
                lesson_id=lesson_id,
                activity_id=activity_id,
                completion_percentage=completion_percentage,
                time_spent=time_spent,
                metadata=metadata
            )

            # Set status based on completion percentage
            if completion_percentage == 100.0:
                progress.status = ProgressStatus.COMPLETED
            elif completion_percentage > 0.0:
                progress.status = ProgressStatus.IN_PROGRESS
            else:
                progress.status = ProgressStatus.NOT_STARTED

            try:
                db.add(progress)
                db.commit()
                db.refresh(progress)
                logger.info(f"Progress created successfully: {progress.id}")
                return progress
            except IntegrityError as e:
                db.rollback()
                logger.error(f"Error creating progress: {e}")
                raise handle_validation_error("Progress creation failed due to a database constraint violation.")

    @staticmethod
    def get_progress_by_id(db: Session, progress_id: str) -> Optional[Progress]:
        """
        Retrieve a progress record by its ID.

        Args:
            db: Database session
            progress_id: ID of the progress record to retrieve

        Returns:
            Progress object if found, None otherwise
        """
        progress = db.query(Progress).filter(Progress.id == progress_id).first()
        if not progress:
            logger.warning(f"Progress not found: {progress_id}")
            return None
        return progress

    @staticmethod
    def get_progress_by_id_or_404(db: Session, progress_id: str, request_id: Optional[str] = None) -> Progress:
        """
        Retrieve a progress record by its ID or raise a 404 error.

        Args:
            db: Database session
            progress_id: ID of the progress record to retrieve
            request_id: Optional request identifier

        Returns:
            Progress object if found

        Raises:
            HTTPException with 404 status if progress not found
        """
        progress = ProgressService.get_progress_by_id(db, progress_id)
        if not progress:
            raise handle_not_found("progress", progress_id, request_id)
        return progress

    @staticmethod
    def get_progress_by_enrollment_and_type(
        db: Session,
        enrollment_id: str,
        progress_type: str,
        module_id: Optional[str] = None,
        lesson_id: Optional[str] = None,
        activity_id: Optional[str] = None
    ) -> Optional[Progress]:
        """
        Retrieve a progress record by enrollment and type with specific entity ID.

        Args:
            db: Database session
            enrollment_id: ID of the enrollment
            progress_type: Type of progress (module, lesson, activity)
            module_id: ID of the module (if progress type is module)
            lesson_id: ID of the lesson (if progress type is lesson)
            activity_id: ID of the activity (if progress type is activity)

        Returns:
            Progress object if found, None otherwise
        """
        try:
            progress_type_enum = ProgressType(progress_type.lower())
        except ValueError:
            raise handle_validation_error(f"Invalid progress type: {progress_type}")

        query = db.query(Progress).filter(Progress.enrollment_id == enrollment_id, Progress.progress_type == progress_type_enum)

        if progress_type_enum == ProgressType.MODULE and module_id:
            query = query.filter(Progress.module_id == module_id)
        elif progress_type_enum == ProgressType.LESSON and lesson_id:
            query = query.filter(Progress.lesson_id == lesson_id)
        elif progress_type_enum == ProgressType.ACTIVITY and activity_id:
            query = query.filter(Progress.activity_id == activity_id)

        progress = query.first()
        if not progress:
            logger.warning(f"Progress not found for enrollment {enrollment_id} and type {progress_type}")
            return None
        return progress

    @staticmethod
    def get_progress_by_enrollment(db: Session, enrollment_id: str, skip: int = 0, limit: int = 100) -> List[Progress]:
        """
        Retrieve all progress records for a specific enrollment.

        Args:
            db: Database session
            enrollment_id: ID of the enrollment
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Progress objects
        """
        progress_records = (
            db.query(Progress)
            .filter(Progress.enrollment_id == enrollment_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
        return progress_records

    @staticmethod
    def update_progress(
        db: Session,
        progress_id: str,
        completion_percentage: Optional[float] = None,
        time_spent: Optional[int] = None,
        metadata: Optional[str] = None
    ) -> Optional[Progress]:
        """
        Update an existing progress record.

        Args:
            db: Database session
            progress_id: ID of the progress record to update
            completion_percentage: New completion percentage (optional)
            time_spent: New time spent (optional)
            metadata: New metadata (optional)

        Returns:
            Updated Progress object if successful, None if progress not found
        """
        progress = ProgressService.get_progress_by_id(db, progress_id)
        if not progress:
            return None

        # Update fields if provided
        if completion_percentage is not None:
            if not Progress.validate_completion_percentage(completion_percentage):
                raise handle_validation_error(f"Invalid completion percentage: {completion_percentage}. Must be between 0.0 and 100.0.")
            progress.completion_percentage = completion_percentage

            # Update status based on completion percentage
            if completion_percentage == 100.0:
                progress.status = ProgressStatus.COMPLETED
            elif completion_percentage > 0.0:
                progress.status = ProgressStatus.IN_PROGRESS
            else:
                progress.status = ProgressStatus.NOT_STARTED

        if time_spent is not None:
            if not Progress.validate_time_spent(time_spent):
                raise handle_validation_error(f"Invalid time spent: {time_spent}. Must be non-negative.")
            progress.time_spent = time_spent

        if metadata is not None:
            progress.metadata = metadata

        # Update the timestamp and last access
        progress.updated_at = func.now()
        progress.last_access = func.now()

        try:
            db.commit()
            db.refresh(progress)
            logger.info(f"Progress updated successfully: {progress.id}")
            return progress
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error updating progress: {e}")
            raise handle_validation_error("Progress update failed due to a database constraint violation.")

    @staticmethod
    def delete_progress(db: Session, progress_id: str) -> bool:
        """
        Delete a progress record by its ID.

        Args:
            db: Database session
            progress_id: ID of the progress record to delete

        Returns:
            True if progress was deleted, False if progress was not found
        """
        progress = ProgressService.get_progress_by_id(db, progress_id)
        if not progress:
            return False

        try:
            db.delete(progress)
            db.commit()
            logger.info(f"Progress deleted successfully: {progress_id}")
            return True
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error deleting progress: {e}")
            raise handle_validation_error("Progress deletion failed due to existing dependencies.")

    @staticmethod
    def increment_time_spent(db: Session, progress_id: str, increment: int) -> Optional[Progress]:
        """
        Increment the time spent on a progress record.

        Args:
            db: Database session
            progress_id: ID of the progress record
            increment: Number of seconds to add to time spent

        Returns:
            Updated Progress object if successful, None if progress not found
        """
        progress = ProgressService.get_progress_by_id(db, progress_id)
        if not progress:
            return None

        if increment < 0:
            raise handle_validation_error("Time increment must be non-negative")

        progress.time_spent += increment
        progress.last_access = func.now()
        progress.updated_at = func.now()

        try:
            db.commit()
            db.refresh(progress)
            logger.info(f"Time spent incremented for progress {progress.id}: {progress.time_spent}s")
            return progress
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error incrementing time spent: {e}")
            raise handle_validation_error("Time increment failed.")

    @staticmethod
    def get_progress_by_type(db: Session, progress_type: str, skip: int = 0, limit: int = 100) -> List[Progress]:
        """
        Get progress records filtered by type.

        Args:
            db: Database session
            progress_type: Type to filter by
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Progress objects
        """
        try:
            progress_type_enum = ProgressType(progress_type.lower())
            progress_records = (
                db.query(Progress)
                .filter(Progress.progress_type == progress_type_enum)
                .offset(skip)
                .limit(limit)
                .all()
            )
            return progress_records
        except ValueError:
            raise handle_validation_error(f"Invalid progress type: {progress_type}. Must be one of {[e.value for e in ProgressType]}")

    @staticmethod
    def get_progress_statistics(db: Session, progress_id: str) -> Dict[str, Any]:
        """
        Get comprehensive statistics for a progress record.

        Args:
            db: Database session
            progress_id: ID of the progress record

        Returns:
            Dictionary with progress statistics
        """
        progress = ProgressService.get_progress_by_id_or_404(db, progress_id)

        stats = {
            "progress_id": progress.id,
            "enrollment_id": progress.enrollment_id,
            "progress_type": progress.progress_type.value,
            "completion_percentage": progress.completion_percentage,
            "status": progress.status.value,
            "time_spent": progress.time_spent,
            "last_access": progress.last_access.isoformat() if progress.last_access else None,
            "created_at": progress.created_at.isoformat() if progress.created_at else None,
            "updated_at": progress.updated_at.isoformat() if progress.updated_at else None,
            "metadata": progress.metadata
        }

        # Add specific entity information based on progress type
        if progress.progress_type == ProgressType.MODULE and progress.module_id:
            module = db.query(Module).filter(Module.id == progress.module_id).first()
            stats["module"] = {
                "id": module.id,
                "title": module.title
            } if module else None
        elif progress.progress_type == ProgressType.LESSON and progress.lesson_id:
            lesson = db.query(Lesson).filter(Lesson.id == progress.lesson_id).first()
            stats["lesson"] = {
                "id": lesson.id,
                "title": lesson.title
            } if lesson else None
        elif progress.progress_type == ProgressType.ACTIVITY and progress.activity_id:
            activity = db.query(Activity).filter(Activity.id == progress.activity_id).first()
            stats["activity"] = {
                "id": activity.id,
                "title": activity.title
            } if activity else None

        return stats

    @staticmethod
    def get_enrollment_progress_summary(db: Session, enrollment_id: str) -> Dict[str, Any]:
        """
        Get a summary of all progress for an enrollment.

        Args:
            db: Database session
            enrollment_id: ID of the enrollment

        Returns:
            Dictionary with progress summary
        """
        progress_records = ProgressService.get_progress_by_enrollment(db, enrollment_id)

        if not progress_records:
            return {
                "total_records": 0,
                "average_completion": 0.0,
                "completed_count": 0,
                "in_progress_count": 0,
                "not_started_count": 0,
                "total_time_spent": 0
            }

        total_completion = sum([pr.completion_percentage for pr in progress_records])
        avg_completion = total_completion / len(progress_records)

        completed_count = sum(1 for pr in progress_records if pr.completion_percentage == 100.0)
        in_progress_count = sum(1 for pr in progress_records if 0 < pr.completion_percentage < 100.0)
        not_started_count = sum(1 for pr in progress_records if pr.completion_percentage == 0.0)
        total_time_spent = sum([pr.time_spent for pr in progress_records])

        summary = {
            "total_records": len(progress_records),
            "average_completion": round(avg_completion, 2),
            "completed_count": completed_count,
            "in_progress_count": in_progress_count,
            "not_started_count": not_started_count,
            "total_time_spent": total_time_spent
        }

        return summary

    @staticmethod
    def get_progress_by_status(db: Session, status: str, skip: int = 0, limit: int = 100) -> List[Progress]:
        """
        Get progress records filtered by status.

        Args:
            db: Database session
            status: Status to filter by
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Progress objects
        """
        try:
            status_enum = ProgressStatus(status.lower())
            progress_records = (
                db.query(Progress)
                .filter(Progress.status == status_enum)
                .offset(skip)
                .limit(limit)
                .all()
            )
            return progress_records
        except ValueError:
            raise handle_validation_error(f"Invalid status: {status}. Must be one of {[e.value for e in ProgressStatus]}")


# Example usage and testing
if __name__ == "__main__":
    print("Progress Service initialized")
    # This would typically be tested through the API layer