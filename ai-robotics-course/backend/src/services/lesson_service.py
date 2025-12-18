"""
Lesson service for the AI Robotics Course Platform.

This module provides business logic for managing course lessons, including
creation, retrieval, updating, and deletion of lesson entities.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import and_, or_, func
from backend.src.models.lesson import Lesson, LessonType
from backend.src.models.module import Module
from backend.src.models.activity import Activity
from backend.src.models.assessment import Assessment
from backend.src.models.progress import Progress, ProgressType, ProgressStatus
from backend.src.api.helpers import handle_validation_error, handle_not_found
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LessonService:
    """Service class for handling lesson-related business logic."""

    @staticmethod
    def create_lesson(
        db: Session,
        module_id: str,
        title: str,
        content: str,
        lesson_type: str,
        duration: Optional[int] = None,
        video_url: Optional[str] = None
    ) -> Lesson:
        """
        Create a new lesson.

        Args:
            db: Database session
            module_id: ID of the module this lesson belongs to
            title: Lesson title
            content: Lesson content in Markdown format
            lesson_type: Type of lesson (theory, practical, assignment, capstone)
            duration: Duration in minutes (optional)
            video_url: URL to video content (optional)

        Returns:
            Created Lesson object
        """
        # Validate inputs
        if not Lesson.validate_title(title):
            raise handle_validation_error(f"Invalid lesson title: {title}. Title must be 1-200 characters.")

        if not Lesson.validate_content(content):
            raise handle_validation_error("Lesson content is required.")

        if duration is not None and not Lesson.validate_duration(duration):
            raise handle_validation_error(f"Invalid lesson duration: {duration}. Duration must be positive.")

        if video_url and not Lesson.validate_video_url(video_url):
            raise handle_validation_error(f"Invalid video URL format: {video_url}")

        # Validate lesson type
        try:
            lesson_type_enum = LessonType(lesson_type.lower())
        except ValueError:
            raise handle_validation_error(f"Invalid lesson type: {lesson_type}. Must be one of {[e.value for e in LessonType]}")

        # Verify module exists
        module = db.query(Module).filter(Module.id == module_id).first()
        if not module:
            raise handle_not_found("module", module_id)

        # Create lesson object
        lesson = Lesson(
            module_id=module_id,
            title=title,
            content=content,
            lesson_type=lesson_type_enum,
            duration=duration,
            video_url=video_url
        )

        try:
            db.add(lesson)
            db.commit()
            db.refresh(lesson)
            logger.info(f"Lesson created successfully: {lesson.id}")
            return lesson
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error creating lesson: {e}")
            raise handle_validation_error("Lesson creation failed due to a database constraint violation.")

    @staticmethod
    def get_lesson_by_id(db: Session, lesson_id: str) -> Optional[Lesson]:
        """
        Retrieve a lesson by its ID.

        Args:
            db: Database session
            lesson_id: ID of the lesson to retrieve

        Returns:
            Lesson object if found, None otherwise
        """
        lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
        if not lesson:
            logger.warning(f"Lesson not found: {lesson_id}")
            return None
        return lesson

    @staticmethod
    def get_lesson_by_id_or_404(db: Session, lesson_id: str, request_id: Optional[str] = None) -> Lesson:
        """
        Retrieve a lesson by its ID or raise a 404 error.

        Args:
            db: Database session
            lesson_id: ID of the lesson to retrieve
            request_id: Optional request identifier

        Returns:
            Lesson object if found

        Raises:
            HTTPException with 404 status if lesson not found
        """
        lesson = LessonService.get_lesson_by_id(db, lesson_id)
        if not lesson:
            raise handle_not_found("lesson", lesson_id, request_id)
        return lesson

    @staticmethod
    def get_lessons_by_module(db: Session, module_id: str, skip: int = 0, limit: int = 100) -> List[Lesson]:
        """
        Retrieve all lessons for a specific module.

        Args:
            db: Database session
            module_id: ID of the module
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Lesson objects
        """
        lessons = (
            db.query(Lesson)
            .filter(Lesson.module_id == module_id)
            .all()
        )
        return lessons

    @staticmethod
    def update_lesson(
        db: Session,
        lesson_id: str,
        title: Optional[str] = None,
        content: Optional[str] = None,
        lesson_type: Optional[str] = None,
        duration: Optional[int] = None,
        video_url: Optional[str] = None
    ) -> Optional[Lesson]:
        """
        Update an existing lesson.

        Args:
            db: Database session
            lesson_id: ID of the lesson to update
            title: New lesson title (optional)
            content: New lesson content (optional)
            lesson_type: New lesson type (optional)
            duration: New duration in minutes (optional)
            video_url: New video URL (optional)

        Returns:
            Updated Lesson object if successful, None if lesson not found
        """
        lesson = LessonService.get_lesson_by_id(db, lesson_id)
        if not lesson:
            return None

        # Update fields if provided
        if title is not None:
            if not Lesson.validate_title(title):
                raise handle_validation_error(f"Invalid lesson title: {title}. Title must be 1-200 characters.")
            lesson.title = title

        if content is not None:
            if not Lesson.validate_content(content):
                raise handle_validation_error("Lesson content is required.")
            lesson.content = content

        if lesson_type is not None:
            try:
                lesson_type_enum = LessonType(lesson_type.lower())
                lesson.lesson_type = lesson_type_enum
            except ValueError:
                raise handle_validation_error(f"Invalid lesson type: {lesson_type}. Must be one of {[e.value for e in LessonType]}")

        if duration is not None:
            if duration is not None and not Lesson.validate_duration(duration):
                raise handle_validation_error(f"Invalid lesson duration: {duration}. Duration must be positive.")
            lesson.duration = duration

        if video_url is not None:
            if video_url and not Lesson.validate_video_url(video_url):
                raise handle_validation_error(f"Invalid video URL format: {video_url}")
            lesson.video_url = video_url

        # Update the timestamp
        lesson.updated_at = func.now()

        try:
            db.commit()
            db.refresh(lesson)
            logger.info(f"Lesson updated successfully: {lesson.id}")
            return lesson
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error updating lesson: {e}")
            raise handle_validation_error("Lesson update failed due to a database constraint violation.")

    @staticmethod
    def delete_lesson(db: Session, lesson_id: str) -> bool:
        """
        Delete a lesson by its ID.

        Args:
            db: Database session
            lesson_id: ID of the lesson to delete

        Returns:
            True if lesson was deleted, False if lesson was not found
        """
        lesson = LessonService.get_lesson_by_id(db, lesson_id)
        if not lesson:
            return False

        try:
            db.delete(lesson)
            db.commit()
            logger.info(f"Lesson deleted successfully: {lesson_id}")
            return True
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error deleting lesson: {e}")
            raise handle_validation_error("Lesson deletion failed due to existing dependencies.")

    @staticmethod
    def get_lesson_activities(db: Session, lesson_id: str) -> List[Activity]:
        """
        Get all activities associated with a lesson.

        Args:
            db: Database session
            lesson_id: ID of the lesson

        Returns:
            List of Activity objects
        """
        activities = db.query(Activity).filter(Activity.lesson_id == lesson_id).all()
        return activities

    @staticmethod
    def get_lesson_assessments(db: Session, lesson_id: str) -> List[Assessment]:
        """
        Get all assessments associated with a lesson.

        Args:
            db: Database session
            lesson_id: ID of the lesson

        Returns:
            List of Assessment objects
        """
        assessments = db.query(Assessment).filter(Assessment.lesson_id == lesson_id).all()
        return assessments

    @staticmethod
    def get_lesson_progress_stats(db: Session, lesson_id: str) -> Dict[str, Any]:
        """
        Get progress statistics for a lesson.

        Args:
            db: Database session
            lesson_id: ID of the lesson

        Returns:
            Dictionary with progress statistics
        """
        # Get all progress records for this lesson
        progress_records = (
            db.query(Progress)
            .filter(Progress.lesson_id == lesson_id)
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
    def search_lessons(db: Session, search_term: str, skip: int = 0, limit: int = 100) -> List[Lesson]:
        """
        Search for lessons by title or content.

        Args:
            db: Database session
            search_term: Term to search for
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Lesson objects matching the search term
        """
        lessons = (
            db.query(Lesson)
            .filter(
                or_(
                    Lesson.title.ilike(f"%{search_term}%"),
                    Lesson.content.ilike(f"%{search_term}%")
                )
            )
            .offset(skip)
            .limit(limit)
            .all()
        )
        return lessons

    @staticmethod
    def get_lessons_by_type(db: Session, lesson_type: str, skip: int = 0, limit: int = 100) -> List[Lesson]:
        """
        Get lessons filtered by type.

        Args:
            db: Database session
            lesson_type: Type to filter by
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Lesson objects
        """
        try:
            lesson_type_enum = LessonType(lesson_type.lower())
            lessons = (
                db.query(Lesson)
                .filter(Lesson.lesson_type == lesson_type_enum)
                .offset(skip)
                .limit(limit)
                .all()
            )
            return lessons
        except ValueError:
            raise handle_validation_error(f"Invalid lesson type: {lesson_type}. Must be one of {[e.value for e in LessonType]}")

    @staticmethod
    def get_lesson_content_preview(db: Session, lesson_id: str, max_length: int = 200) -> str:
        """
        Get a preview of the lesson content.

        Args:
            db: Database session
            lesson_id: ID of the lesson
            max_length: Maximum length of the preview

        Returns:
            Preview of the lesson content
        """
        lesson = LessonService.get_lesson_by_id_or_404(db, lesson_id)
        content = lesson.content
        if len(content) > max_length:
            # Try to cut at a word boundary
            preview = content[:max_length].rsplit(' ', 1)[0] + "..."
        else:
            preview = content
        return preview

    @staticmethod
    def get_lesson_with_relationships(db: Session, lesson_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a lesson with its related data (activities, assessments).

        Args:
            db: Database session
            lesson_id: ID of the lesson

        Returns:
            Dictionary with lesson data and related information
        """
        lesson = LessonService.get_lesson_by_id(db, lesson_id)
        if not lesson:
            return None

        activities = LessonService.get_lesson_activities(db, lesson_id)
        assessments = LessonService.get_lesson_assessments(db, lesson_id)

        return {
            "lesson": lesson.to_dict(),
            "activities": [activity.to_dict() for activity in activities],
            "assessments": [assessment.to_dict() for assessment in assessments]
        }

    @staticmethod
    def validate_lesson_content(content: str) -> bool:
        """
        Validate lesson content format and structure.

        Args:
            content: Content to validate

        Returns:
            True if content is valid
        """
        # Basic validation - content should not be empty
        if not content or len(content.strip()) == 0:
            return False

        # Additional validation could be added here (e.g., Markdown syntax validation)
        return True

    @staticmethod
    def get_lesson_navigation(db: Session, lesson_id: str) -> Dict[str, Optional[str]]:
        """
        Get navigation information for a lesson (previous and next lessons).

        Args:
            db: Database session
            lesson_id: ID of the current lesson

        Returns:
            Dictionary with previous and next lesson IDs
        """
        current_lesson = LessonService.get_lesson_by_id_or_404(db, lesson_id)

        # Get all lessons in the same module, ordered by some criteria
        # For this example, we'll assume lessons are ordered by creation date
        lessons_in_module = (
            db.query(Lesson)
            .filter(Lesson.module_id == current_lesson.module_id)
            .order_by(Lesson.created_at)
            .all()
        )

        current_index = None
        for i, lesson in enumerate(lessons_in_module):
            if lesson.id == current_lesson.id:
                current_index = i
                break

        if current_index is None:
            return {"previous": None, "next": None}

        prev_id = lessons_in_module[current_index - 1].id if current_index > 0 else None
        next_id = lessons_in_module[current_index + 1].id if current_index < len(lessons_in_module) - 1 else None

        return {"previous": prev_id, "next": next_id}


# Example usage and testing
if __name__ == "__main__":
    print("Lesson Service initialized")
    # This would typically be tested through the API layer