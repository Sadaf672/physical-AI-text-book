"""
Activity service for the AI Robotics Course Platform.

This module provides business logic for managing course activities, including
creation, retrieval, updating, and deletion of activity entities.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import and_, or_, func
from backend.src.models.activity import Activity, ActivityType
from backend.src.models.lesson import Lesson
from backend.src.models.module import Module
from backend.src.models.course import Course
from backend.src.models.submission import Submission
from backend.src.models.progress import Progress, ProgressType, ProgressStatus
from backend.src.api.helpers import handle_validation_error, handle_not_found
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ActivityService:
    """Service class for handling activity-related business logic."""

    @staticmethod
    def create_activity(
        db: Session,
        lesson_id: str,
        title: str,
        description: str,
        activity_type: str,
        instructions: Optional[str] = None,
        parameters: Optional[str] = None
    ) -> Activity:
        """
        Create a new activity.

        Args:
            db: Database session
            lesson_id: ID of the lesson this activity belongs to
            title: Activity title
            description: Activity description
            activity_type: Type of activity (simulation, hardware, ai_model, code_exercise)
            instructions: Activity instructions in Markdown format (optional)
            parameters: JSON string with activity-specific configuration (optional)

        Returns:
            Created Activity object
        """
        # Validate inputs
        if not Activity.validate_title(title):
            raise handle_validation_error(f"Invalid activity title: {title}. Title must be 1-200 characters.")

        if not Activity.validate_description(description):
            raise handle_validation_error("Activity description is required.")

        if parameters and not Activity.validate_parameters(parameters):
            raise handle_validation_error("Invalid parameters JSON format.")

        # Validate activity type
        try:
            activity_type_enum = ActivityType(activity_type.lower())
        except ValueError:
            raise handle_validation_error(f"Invalid activity type: {activity_type}. Must be one of {[e.value for e in ActivityType]}")

        # Verify lesson exists
        lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
        if not lesson:
            raise handle_not_found("lesson", lesson_id)

        # Create activity object
        activity = Activity(
            lesson_id=lesson_id,
            title=title,
            description=description,
            activity_type=activity_type_enum,
            instructions=instructions,
            parameters=parameters
        )

        try:
            db.add(activity)
            db.commit()
            db.refresh(activity)
            logger.info(f"Activity created successfully: {activity.id}")
            return activity
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error creating activity: {e}")
            raise handle_validation_error("Activity creation failed due to a database constraint violation.")

    @staticmethod
    def get_activity_by_id(db: Session, activity_id: str) -> Optional[Activity]:
        """
        Retrieve an activity by its ID.

        Args:
            db: Database session
            activity_id: ID of the activity to retrieve

        Returns:
            Activity object if found, None otherwise
        """
        activity = db.query(Activity).filter(Activity.id == activity_id).first()
        if not activity:
            logger.warning(f"Activity not found: {activity_id}")
            return None
        return activity

    @staticmethod
    def get_activity_by_id_or_404(db: Session, activity_id: str, request_id: Optional[str] = None) -> Activity:
        """
        Retrieve an activity by its ID or raise a 404 error.

        Args:
            db: Database session
            activity_id: ID of the activity to retrieve
            request_id: Optional request identifier

        Returns:
            Activity object if found

        Raises:
            HTTPException with 404 status if activity not found
        """
        activity = ActivityService.get_activity_by_id(db, activity_id)
        if not activity:
            raise handle_not_found("activity", activity_id, request_id)
        return activity

    @staticmethod
    def get_activities_by_lesson(db: Session, lesson_id: str, skip: int = 0, limit: int = 100) -> List[Activity]:
        """
        Retrieve all activities for a specific lesson.

        Args:
            db: Database session
            lesson_id: ID of the lesson
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Activity objects
        """
        activities = (
            db.query(Activity)
            .filter(Activity.lesson_id == lesson_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
        return activities

    @staticmethod
    def get_activities_by_module(db: Session, module_id: str, skip: int = 0, limit: int = 100) -> List[Activity]:
        """
        Retrieve all activities for a specific module (through lessons).

        Args:
            db: Database session
            module_id: ID of the module
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Activity objects
        """
        activities = (
            db.query(Activity)
            .join(Lesson)
            .filter(Lesson.module_id == module_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
        return activities

    @staticmethod
    def get_activities_by_course(db: Session, course_id: str, skip: int = 0, limit: int = 100) -> List[Activity]:
        """
        Retrieve all activities for a specific course (through modules and lessons).

        Args:
            db: Database session
            course_id: ID of the course
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Activity objects
        """
        activities = (
            db.query(Activity)
            .join(Lesson)
            .join(Module)
            .filter(Module.course_id == course_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
        return activities

    @staticmethod
    def update_activity(
        db: Session,
        activity_id: str,
        title: Optional[str] = None,
        description: Optional[str] = None,
        activity_type: Optional[str] = None,
        instructions: Optional[str] = None,
        parameters: Optional[str] = None
    ) -> Optional[Activity]:
        """
        Update an existing activity.

        Args:
            db: Database session
            activity_id: ID of the activity to update
            title: New activity title (optional)
            description: New activity description (optional)
            activity_type: New activity type (optional)
            instructions: New instructions (optional)
            parameters: New parameters (optional)

        Returns:
            Updated Activity object if successful, None if activity not found
        """
        activity = ActivityService.get_activity_by_id(db, activity_id)
        if not activity:
            return None

        # Update fields if provided
        if title is not None:
            if not Activity.validate_title(title):
                raise handle_validation_error(f"Invalid activity title: {title}. Title must be 1-200 characters.")
            activity.title = title

        if description is not None:
            if not Activity.validate_description(description):
                raise handle_validation_error("Activity description is required.")
            activity.description = description

        if activity_type is not None:
            try:
                activity_type_enum = ActivityType(activity_type.lower())
                activity.activity_type = activity_type_enum
            except ValueError:
                raise handle_validation_error(f"Invalid activity type: {activity_type}. Must be one of {[e.value for e in ActivityType]}")

        if instructions is not None:
            activity.instructions = instructions

        if parameters is not None:
            if parameters and not Activity.validate_parameters(parameters):
                raise handle_validation_error("Invalid parameters JSON format.")
            activity.parameters = parameters

        # Update the timestamp
        activity.updated_at = func.now()

        try:
            db.commit()
            db.refresh(activity)
            logger.info(f"Activity updated successfully: {activity.id}")
            return activity
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error updating activity: {e}")
            raise handle_validation_error("Activity update failed due to a database constraint violation.")

    @staticmethod
    def delete_activity(db: Session, activity_id: str) -> bool:
        """
        Delete an activity by its ID.

        Args:
            db: Database session
            activity_id: ID of the activity to delete

        Returns:
            True if activity was deleted, False if activity was not found
        """
        activity = ActivityService.get_activity_by_id(db, activity_id)
        if not activity:
            return False

        try:
            db.delete(activity)
            db.commit()
            logger.info(f"Activity deleted successfully: {activity_id}")
            return True
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error deleting activity: {e}")
            raise handle_validation_error("Activity deletion failed due to existing dependencies.")

    @staticmethod
    def get_activity_submissions(db: Session, activity_id: str) -> List[Submission]:
        """
        Get all submissions for an activity.

        Args:
            db: Database session
            activity_id: ID of the activity

        Returns:
            List of Submission objects
        """
        submissions = db.query(Submission).filter(Submission.activity_id == activity_id).all()
        return submissions

    @staticmethod
    def get_activity_progress(db: Session, activity_id: str) -> List[Progress]:
        """
        Get all progress records for an activity.

        Args:
            db: Database session
            activity_id: ID of the activity

        Returns:
            List of Progress objects
        """
        progress_records = (
            db.query(Progress)
            .filter(Progress.activity_id == activity_id)
            .all()
        )
        return progress_records

    @staticmethod
    def get_activity_statistics(db: Session, activity_id: str) -> Dict[str, Any]:
        """
        Get comprehensive statistics for an activity.

        Args:
            db: Database session
            activity_id: ID of the activity

        Returns:
            Dictionary with activity statistics
        """
        activity = ActivityService.get_activity_by_id_or_404(db, activity_id)

        # Get submissions for this activity
        submissions = ActivityService.get_activity_submissions(db, activity_id)
        submission_count = len(submissions)

        # Get progress records for this activity
        progress_records = ActivityService.get_activity_progress(db, activity_id)
        progress_count = len(progress_records)

        # Calculate statistics
        if progress_records:
            total_progress = sum([pr.completion_percentage for pr in progress_records])
            avg_completion = total_progress / len(progress_records)

            completed_count = sum(1 for pr in progress_records if pr.completion_percentage == 100.0)
            in_progress_count = sum(1 for pr in progress_records if 0 < pr.completion_percentage < 100.0)
        else:
            avg_completion = 0.0
            completed_count = 0
            in_progress_count = 0

        stats = {
            "activity_id": activity.id,
            "title": activity.title,
            "description": activity.description,
            "activity_type": activity.activity_type.value,
            "instructions_present": activity.instructions is not None,
            "parameters_present": activity.parameters is not None,
            "submission_count": submission_count,
            "progress_count": progress_count,
            "average_completion": round(avg_completion, 2),
            "completed_count": completed_count,
            "in_progress_count": in_progress_count,
            "created_at": activity.created_at.isoformat() if activity.created_at else None,
            "updated_at": activity.updated_at.isoformat() if activity.updated_at else None
        }

        return stats

    @staticmethod
    def get_activities_by_type(db: Session, activity_type: str, skip: int = 0, limit: int = 100) -> List[Activity]:
        """
        Get activities filtered by type.

        Args:
            db: Database session
            activity_type: Type to filter by
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Activity objects
        """
        try:
            activity_type_enum = ActivityType(activity_type.lower())
            activities = (
                db.query(Activity)
                .filter(Activity.activity_type == activity_type_enum)
                .offset(skip)
                .limit(limit)
                .all()
            )
            return activities
        except ValueError:
            raise handle_validation_error(f"Invalid activity type: {activity_type}. Must be one of {[e.value for e in ActivityType]}")

    @staticmethod
    def search_activities(db: Session, search_term: str, skip: int = 0, limit: int = 100) -> List[Activity]:
        """
        Search for activities by title or description.

        Args:
            db: Database session
            search_term: Term to search for
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Activity objects matching the search term
        """
        activities = (
            db.query(Activity)
            .filter(
                or_(
                    Activity.title.ilike(f"%{search_term}%"),
                    Activity.description.ilike(f"%{search_term}%")
                )
            )
            .offset(skip)
            .limit(limit)
            .all()
        )
        return activities

    @staticmethod
    def get_activity_with_relationships(db: Session, activity_id: str) -> Optional[Dict[str, Any]]:
        """
        Get an activity with its related data (lesson, module, course).

        Args:
            db: Database session
            activity_id: ID of the activity

        Returns:
            Dictionary with activity data and related information
        """
        activity = ActivityService.get_activity_by_id(db, activity_id)
        if not activity:
            return None

        lesson = db.query(Lesson).filter(Lesson.id == activity.lesson_id).first()
        module = db.query(Module).join(Lesson).filter(Lesson.id == activity.lesson_id).first()
        course = db.query(Course).join(Module).join(Lesson).filter(Lesson.id == activity.lesson_id).first()

        submissions = ActivityService.get_activity_submissions(db, activity_id)
        progress_records = ActivityService.get_activity_progress(db, activity_id)

        return {
            "activity": activity.to_dict(),
            "lesson": lesson.to_dict() if lesson else None,
            "module": module.to_dict() if module else None,
            "course": course.to_dict() if course else None,
            "submissions": [sub.to_dict() for sub in submissions],
            "progress_records": [pr.to_dict() for pr in progress_records]
        }

    @staticmethod
    def get_activities_with_progress(db: Session, lesson_id: str, student_id: str) -> List[Dict[str, Any]]:
        """
        Get activities in a lesson with progress information for a specific student.

        Args:
            db: Database session
            lesson_id: ID of the lesson
            student_id: ID of the student

        Returns:
            List of dictionaries with activity and progress information
        """
        from backend.src.models.enrollment import Enrollment

        # Get all activities in the lesson
        activities = ActivityService.get_activities_by_lesson(db, lesson_id)

        result = []
        for activity in activities:
            # Find the enrollment for this student in the course
            module = db.query(Module).join(Lesson).filter(Lesson.id == lesson_id).first()
            course_id = module.course_id if module else None

            if course_id:
                enrollment = (
                    db.query(Enrollment)
                    .filter(and_(Enrollment.student_id == student_id, Enrollment.course_id == course_id))
                    .first()
                )

                if enrollment:
                    # Find progress for this activity
                    progress = (
                        db.query(Progress)
                        .filter(and_(
                            Progress.enrollment_id == enrollment.id,
                            Progress.activity_id == activity.id
                        ))
                        .first()
                    )
                else:
                    progress = None
            else:
                progress = None

            result.append({
                "activity": activity.to_dict(),
                "progress": progress.to_dict() if progress else None
            })

        return result

    @staticmethod
    def get_activity_navigation(db: Session, activity_id: str) -> Dict[str, Optional[str]]:
        """
        Get navigation information for an activity (previous and next activities in the lesson).

        Args:
            db: Database session
            activity_id: ID of the current activity

        Returns:
            Dictionary with previous and next activity IDs
        """
        current_activity = ActivityService.get_activity_by_id_or_404(db, activity_id)

        # Get all activities in the same lesson, ordered by creation date
        activities_in_lesson = (
            db.query(Activity)
            .filter(Activity.lesson_id == current_activity.lesson_id)
            .order_by(Activity.created_at)
            .all()
        )

        current_index = None
        for i, activity in enumerate(activities_in_lesson):
            if activity.id == current_activity.id:
                current_index = i
                break

        if current_index is None:
            return {"previous": None, "next": None}

        prev_id = activities_in_lesson[current_index - 1].id if current_index > 0 else None
        next_id = activities_in_lesson[current_index + 1].id if current_index < len(activities_in_lesson) - 1 else None

        return {"previous": prev_id, "next": next_id}


# Example usage and testing
if __name__ == "__main__":
    print("Activity Service initialized")
    # This would typically be tested through the API layer