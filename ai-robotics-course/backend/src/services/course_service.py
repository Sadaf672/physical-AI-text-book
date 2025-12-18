"""
Course service for the AI Robotics Course Platform.

This module provides business logic for managing courses, including
creation, retrieval, updating, and deletion of course entities.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import and_, or_, func
from backend.src.models.course import Course, CourseDifficulty, CourseStatus
from backend.src.models.module import Module
from backend.src.models.lesson import Lesson
from backend.src.models.enrollment import Enrollment
from backend.src.models.progress import Progress
from backend.src.api.helpers import handle_validation_error, handle_not_found
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CourseService:
    """Service class for handling course-related business logic."""

    @staticmethod
    def create_course(
        db: Session,
        title: str,
        description: str,
        duration: int,
        difficulty_level: str,
        status: str = "draft"
    ) -> Course:
        """
        Create a new course.

        Args:
            db: Database session
            title: Course title
            description: Course description
            duration: Course duration in hours
            difficulty_level: Course difficulty level
            status: Course status (default: draft)

        Returns:
            Created Course object
        """
        # Validate inputs
        if not Course.validate_title(title):
            raise handle_validation_error(f"Invalid course title: {title}. Title must be 3-100 characters.")

        if not Course.validate_description(description):
            raise handle_validation_error("Course description is required.")

        if not Course.validate_duration(duration):
            raise handle_validation_error(f"Invalid course duration: {duration}. Duration must be positive.")

        # Validate difficulty level
        try:
            difficulty_enum = CourseDifficulty(difficulty_level.lower())
        except ValueError:
            raise handle_validation_error(f"Invalid difficulty level: {difficulty_level}. Must be one of {[e.value for e in CourseDifficulty]}")

        # Validate status
        try:
            status_enum = CourseStatus(status.lower())
        except ValueError:
            raise handle_validation_error(f"Invalid status: {status}. Must be one of {[e.value for e in CourseStatus]}")

        # Create course object
        course = Course(
            title=title,
            description=description,
            duration=duration,
            difficulty_level=difficulty_enum,
            status=status_enum
        )

        try:
            db.add(course)
            db.commit()
            db.refresh(course)
            logger.info(f"Course created successfully: {course.id}")
            return course
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error creating course: {e}")
            raise handle_validation_error("Course creation failed due to a database constraint violation.")

    @staticmethod
    def get_course_by_id(db: Session, course_id: str) -> Optional[Course]:
        """
        Retrieve a course by its ID.

        Args:
            db: Database session
            course_id: ID of the course to retrieve

        Returns:
            Course object if found, None otherwise
        """
        course = db.query(Course).filter(Course.id == course_id).first()
        if not course:
            logger.warning(f"Course not found: {course_id}")
            return None
        return course

    @staticmethod
    def get_course_by_id_or_404(db: Session, course_id: str, request_id: Optional[str] = None) -> Course:
        """
        Retrieve a course by its ID or raise a 404 error.

        Args:
            db: Database session
            course_id: ID of the course to retrieve
            request_id: Optional request ID for logging

        Returns:
            Course object if found

        Raises:
            HTTPException with 404 status if course not found
        """
        course = CourseService.get_course_by_id(db, course_id)
        if not course:
            raise handle_not_found("course", course_id, request_id)
        return course

    @staticmethod
    def get_all_courses(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        status: Optional[str] = None,
        difficulty: Optional[str] = None
    ) -> List[Course]:
        """
        Retrieve all courses with optional filtering and pagination.

        Args:
            db: Database session
            skip: Number of records to skip
            limit: Maximum number of records to return
            status: Filter by course status
            difficulty: Filter by difficulty level

        Returns:
            List of Course objects
        """
        query = db.query(Course)

        # Apply filters
        if status:
            try:
                status_enum = CourseStatus(status.lower())
                query = query.filter(Course.status == status_enum)
            except ValueError:
                raise handle_validation_error(f"Invalid status filter: {status}")

        if difficulty:
            try:
                difficulty_enum = CourseDifficulty(difficulty.lower())
                query = query.filter(Course.difficulty_level == difficulty_enum)
            except ValueError:
                raise handle_validation_error(f"Invalid difficulty filter: {difficulty}")

        # Apply pagination
        courses = query.offset(skip).limit(limit).all()
        return courses

    @staticmethod
    def update_course(
        db: Session,
        course_id: str,
        title: Optional[str] = None,
        description: Optional[str] = None,
        duration: Optional[int] = None,
        difficulty_level: Optional[str] = None,
        status: Optional[str] = None
    ) -> Optional[Course]:
        """
        Update an existing course.

        Args:
            db: Database session
            course_id: ID of the course to update
            title: New course title (optional)
            description: New course description (optional)
            duration: New course duration (optional)
            difficulty_level: New difficulty level (optional)
            status: New status (optional)

        Returns:
            Updated Course object if successful, None if course not found
        """
        course = CourseService.get_course_by_id(db, course_id)
        if not course:
            return None

        # Update fields if provided
        if title is not None:
            if not Course.validate_title(title):
                raise handle_validation_error(f"Invalid course title: {title}. Title must be 3-100 characters.")
            course.title = title

        if description is not None:
            if not Course.validate_description(description):
                raise handle_validation_error("Course description is required.")
            course.description = description

        if duration is not None:
            if not Course.validate_duration(duration):
                raise handle_validation_error(f"Invalid course duration: {duration}. Duration must be positive.")
            course.duration = duration

        if difficulty_level is not None:
            try:
                difficulty_enum = CourseDifficulty(difficulty_level.lower())
                course.difficulty_level = difficulty_enum
            except ValueError:
                raise handle_validation_error(f"Invalid difficulty level: {difficulty_level}. Must be one of {[e.value for e in CourseDifficulty]}")

        if status is not None:
            try:
                status_enum = CourseStatus(status.lower())
                course.status = status_enum
            except ValueError:
                raise handle_validation_error(f"Invalid status: {status}. Must be one of {[e.value for e in CourseStatus]}")

        # Update the timestamp
        course.updated_at = func.now()

        try:
            db.commit()
            db.refresh(course)
            logger.info(f"Course updated successfully: {course.id}")
            return course
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error updating course: {e}")
            raise handle_validation_error("Course update failed due to a database constraint violation.")

    @staticmethod
    def delete_course(db: Session, course_id: str) -> bool:
        """
        Delete a course by its ID.

        Args:
            db: Database session
            course_id: ID of the course to delete

        Returns:
            True if course was deleted, False if course was not found
        """
        course = CourseService.get_course_by_id(db, course_id)
        if not course:
            return False

        try:
            db.delete(course)
            db.commit()
            logger.info(f"Course deleted successfully: {course_id}")
            return True
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error deleting course: {e}")
            raise handle_validation_error("Course deletion failed due to existing dependencies.")

    @staticmethod
    def get_course_modules(db: Session, course_id: str) -> List[Module]:
        """
        Get all modules associated with a course.

        Args:
            db: Database session
            course_id: ID of the course

        Returns:
            List of Module objects
        """
        modules = db.query(Module).filter(Module.course_id == course_id).order_by(Module.order).all()
        return modules

    @staticmethod
    def get_course_lessons(db: Session, course_id: str) -> List[Lesson]:
        """
        Get all lessons associated with a course (through modules).

        Args:
            db: Database session
            course_id: ID of the course

        Returns:
            List of Lesson objects
        """
        lessons = (
            db.query(Lesson)
            .join(Module)
            .filter(Module.course_id == course_id)
            .all()
        )
        return lessons

    @staticmethod
    def get_course_enrollment_count(db: Session, course_id: str) -> int:
        """
        Get the number of students enrolled in a course.

        Args:
            db: Database session
            course_id: ID of the course

        Returns:
            Number of enrolled students
        """
        count = db.query(Enrollment).filter(Enrollment.course_id == course_id).count()
        return count

    @staticmethod
    def get_course_progress_stats(db: Session, course_id: str) -> Dict[str, Any]:
        """
        Get progress statistics for a course.

        Args:
            db: Database session
            course_id: ID of the course

        Returns:
            Dictionary with progress statistics
        """
        # Get total number of enrolled students
        total_enrolled = db.query(Enrollment).filter(Enrollment.course_id == course_id).count()

        # Get number of students with progress records
        progress_records = (
            db.query(Progress)
            .join(Enrollment)
            .filter(Enrollment.course_id == course_id)
            .all()
        )

        # Calculate average progress
        total_progress = sum([pr.completion_percentage for pr in progress_records])
        avg_progress = total_progress / len(progress_records) if progress_records else 0.0

        # Count students who completed the course
        completed_count = sum(1 for pr in progress_records if pr.completion_percentage == 100.0)

        stats = {
            "total_enrolled": total_enrolled,
            "students_with_progress": len(progress_records),
            "average_progress": round(avg_progress, 2),
            "completed_count": completed_count,
            "completion_rate": round((completed_count / total_enrolled * 100) if total_enrolled > 0 else 0, 2)
        }

        return stats

    @staticmethod
    def publish_course(db: Session, course_id: str) -> Optional[Course]:
        """
        Publish a course (change status to published).

        Args:
            db: Database session
            course_id: ID of the course to publish

        Returns:
            Updated Course object if successful, None if course not found
        """
        course = CourseService.get_course_by_id(db, course_id)
        if not course:
            return None

        # Verify course has required content before publishing
        modules = CourseService.get_course_modules(db, course_id)
        if not modules:
            raise handle_validation_error("Cannot publish course: No modules defined.")

        # Update status to published
        course.status = CourseStatus.PUBLISHED
        course.updated_at = func.now()

        try:
            db.commit()
            db.refresh(course)
            logger.info(f"Course published successfully: {course.id}")
            return course
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error publishing course: {e}")
            raise handle_validation_error("Course publishing failed.")

    @staticmethod
    def search_courses(db: Session, search_term: str, skip: int = 0, limit: int = 100) -> List[Course]:
        """
        Search for courses by title or description.

        Args:
            db: Database session
            search_term: Term to search for
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Course objects matching the search term
        """
        courses = (
            db.query(Course)
            .filter(
                or_(
                    Course.title.ilike(f"%{search_term}%"),
                    Course.description.ilike(f"%{search_term}%")
                )
            )
            .offset(skip)
            .limit(limit)
            .all()
        )
        return courses

    @staticmethod
    def get_popular_courses(db: Session, limit: int = 10) -> List[Course]:
        """
        Get the most popular courses based on enrollment count.

        Args:
            db: Database session
            limit: Maximum number of courses to return

        Returns:
            List of Course objects ordered by enrollment count
        """
        popular_courses = (
            db.query(Course)
            .join(Enrollment, Course.id == Enrollment.course_id, isouter=True)
            .group_by(Course.id)
            .order_by(func.count(Enrollment.id).desc())
            .limit(limit)
            .all()
        )
        return popular_courses

    @staticmethod
    def get_courses_by_difficulty(db: Session, difficulty: str, skip: int = 0, limit: int = 100) -> List[Course]:
        """
        Get courses filtered by difficulty level.

        Args:
            db: Database session
            difficulty: Difficulty level to filter by
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Course objects
        """
        try:
            difficulty_enum = CourseDifficulty(difficulty.lower())
            courses = (
                db.query(Course)
                .filter(Course.difficulty_level == difficulty_enum)
                .offset(skip)
                .limit(limit)
                .all()
            )
            return courses
        except ValueError:
            raise handle_validation_error(f"Invalid difficulty level: {difficulty}. Must be one of {[e.value for e in CourseDifficulty]}")


# Example usage and testing
if __name__ == "__main__":
    print("Course Service initialized")
    # This would typically be tested through the API layer