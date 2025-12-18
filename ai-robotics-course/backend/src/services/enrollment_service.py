"""
Enrollment service for the AI Robotics Course Platform.

This module provides business logic for managing student enrollments in courses, including
creation, retrieval, updating, and deletion of enrollment entities.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import and_, or_, func
from backend.src.models.enrollment import Enrollment, EnrollmentStatus
from backend.src.models.student import Student
from backend.src.models.course import Course
from backend.src.models.progress import Progress
from backend.src.models.submission import Submission
from backend.src.models.grade import Grade
from backend.src.api.helpers import handle_validation_error, handle_not_found
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EnrollmentService:
    """Service class for handling enrollment-related business logic."""

    @staticmethod
    def create_enrollment(
        db: Session,
        student_id: str,
        course_id: str
    ) -> Enrollment:
        """
        Create a new enrollment.

        Args:
            db: Database session
            student_id: ID of the student to enroll
            course_id: ID of the course to enroll in

        Returns:
            Created Enrollment object
        """
        # Verify student exists
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise handle_not_found("student", student_id)

        # Verify course exists
        course = db.query(Course).filter(Course.id == course_id).first()
        if not course:
            raise handle_not_found("course", course_id)

        # Check if student is already enrolled in this course
        existing_enrollment = (
            db.query(Enrollment)
            .filter(and_(Enrollment.student_id == student_id, Enrollment.course_id == course_id))
            .first()
        )
        if existing_enrollment:
            if existing_enrollment.status != EnrollmentStatus.DROPPED:
                raise handle_validation_error(f"Student {student_id} is already enrolled in course {course_id}")
            else:
                # If student was dropped, update the existing enrollment instead of creating a new one
                existing_enrollment.status = EnrollmentStatus.ENROLLED
                existing_enrollment.enrollment_date = func.now()
                existing_enrollment.progress_percentage = 0.0
                db.commit()
                db.refresh(existing_enrollment)
                logger.info(f"Student re-enrolled in course: {existing_enrollment.id}")
                return existing_enrollment

        # Create enrollment object
        enrollment = Enrollment(
            student_id=student_id,
            course_id=course_id,
            status=EnrollmentStatus.ENROLLED
        )

        try:
            db.add(enrollment)
            db.commit()
            db.refresh(enrollment)
            logger.info(f"Enrollment created successfully: {enrollment.id}")
            return enrollment
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error creating enrollment: {e}")
            raise handle_validation_error("Enrollment creation failed due to a database constraint violation.")

    @staticmethod
    def get_enrollment_by_id(db: Session, enrollment_id: str) -> Optional[Enrollment]:
        """
        Retrieve an enrollment by its ID.

        Args:
            db: Database session
            enrollment_id: ID of the enrollment to retrieve

        Returns:
            Enrollment object if found, None otherwise
        """
        enrollment = db.query(Enrollment).filter(Enrollment.id == enrollment_id).first()
        if not enrollment:
            logger.warning(f"Enrollment not found: {enrollment_id}")
            return None
        return enrollment

    @staticmethod
    def get_enrollment_by_id_or_404(db: Session, enrollment_id: str, request_id: Optional[str] = None) -> Enrollment:
        """
        Retrieve an enrollment by its ID or raise a 404 error.

        Args:
            db: Database session
            enrollment_id: ID of the enrollment to retrieve
            request_id: Optional request identifier

        Returns:
            Enrollment object if found

        Raises:
            HTTPException with 404 status if enrollment not found
        """
        enrollment = EnrollmentService.get_enrollment_by_id(db, enrollment_id)
        if not enrollment:
            raise handle_not_found("enrollment", enrollment_id, request_id)
        return enrollment

    @staticmethod
    def get_enrollment_by_student_and_course(db: Session, student_id: str, course_id: str) -> Optional[Enrollment]:
        """
        Retrieve an enrollment by student and course IDs.

        Args:
            db: Database session
            student_id: ID of the student
            course_id: ID of the course

        Returns:
            Enrollment object if found, None otherwise
        """
        enrollment = (
            db.query(Enrollment)
            .filter(and_(Enrollment.student_id == student_id, Enrollment.course_id == course_id))
            .first()
        )
        if not enrollment:
            logger.warning(f"Enrollment not found for student {student_id} in course {course_id}")
            return None
        return enrollment

    @staticmethod
    def get_enrollments_by_student(db: Session, student_id: str, skip: int = 0, limit: int = 100) -> List[Enrollment]:
        """
        Retrieve all enrollments for a specific student.

        Args:
            db: Database session
            student_id: ID of the student
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Enrollment objects
        """
        enrollments = (
            db.query(Enrollment)
            .filter(Enrollment.student_id == student_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
        return enrollments

    @staticmethod
    def get_enrollments_by_course(db: Session, course_id: str, skip: int = 0, limit: int = 100) -> List[Enrollment]:
        """
        Retrieve all enrollments for a specific course.

        Args:
            db: Database session
            course_id: ID of the course
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Enrollment objects
        """
        enrollments = (
            db.query(Enrollment)
            .filter(Enrollment.course_id == course_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
        return enrollments

    @staticmethod
    def update_enrollment(
        db: Session,
        enrollment_id: str,
        status: Optional[str] = None,
        progress_percentage: Optional[float] = None
    ) -> Optional[Enrollment]:
        """
        Update an existing enrollment.

        Args:
            db: Database session
            enrollment_id: ID of the enrollment to update
            status: New enrollment status (optional)
            progress_percentage: New progress percentage (optional)

        Returns:
            Updated Enrollment object if successful, None if enrollment not found
        """
        enrollment = EnrollmentService.get_enrollment_by_id(db, enrollment_id)
        if not enrollment:
            return None

        # Update fields if provided
        if status is not None:
            try:
                status_enum = EnrollmentStatus(status.lower())
                enrollment.status = status_enum
            except ValueError:
                raise handle_validation_error(f"Invalid status: {status}. Must be one of {[e.value for e in EnrollmentStatus]}")

        if progress_percentage is not None:
            if not Enrollment.validate_progress_percentage(progress_percentage):
                raise handle_validation_error(f"Invalid progress percentage: {progress_percentage}. Must be between 0.0 and 100.0.")
            enrollment.progress_percentage = progress_percentage

        # Update the timestamp
        enrollment.updated_at = func.now()

        try:
            db.commit()
            db.refresh(enrollment)
            logger.info(f"Enrollment updated successfully: {enrollment.id}")
            return enrollment
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error updating enrollment: {e}")
            raise handle_validation_error("Enrollment update failed due to a database constraint violation.")

    @staticmethod
    def delete_enrollment(db: Session, enrollment_id: str) -> bool:
        """
        Delete an enrollment by its ID.

        Args:
            db: Database session
            enrollment_id: ID of the enrollment to delete

        Returns:
            True if enrollment was deleted, False if enrollment was not found
        """
        enrollment = EnrollmentService.get_enrollment_by_id(db, enrollment_id)
        if not enrollment:
            return False

        try:
            db.delete(enrollment)
            db.commit()
            logger.info(f"Enrollment deleted successfully: {enrollment_id}")
            return True
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error deleting enrollment: {e}")
            raise handle_validation_error("Enrollment deletion failed due to existing dependencies.")

    @staticmethod
    def drop_student_from_course(db: Session, student_id: str, course_id: str) -> Optional[Enrollment]:
        """
        Drop a student from a course (update status to dropped).

        Args:
            db: Database session
            student_id: ID of the student
            course_id: ID of the course

        Returns:
            Updated Enrollment object if successful, None if enrollment not found
        """
        enrollment = EnrollmentService.get_enrollment_by_student_and_course(db, student_id, course_id)
        if not enrollment:
            return None

        enrollment.status = EnrollmentStatus.DROPPED
        enrollment.updated_at = func.now()

        try:
            db.commit()
            db.refresh(enrollment)
            logger.info(f"Student {student_id} dropped from course {course_id}")
            return enrollment
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error dropping student from course: {e}")
            raise handle_validation_error("Student drop failed.")

    @staticmethod
    def get_student_enrollment_status(db: Session, student_id: str, course_id: str) -> Optional[str]:
        """
        Get the enrollment status for a specific student in a specific course.

        Args:
            db: Database session
            student_id: ID of the student
            course_id: ID of the course

        Returns:
            Enrollment status as a string, or None if not enrolled
        """
        enrollment = EnrollmentService.get_enrollment_by_student_and_course(db, student_id, course_id)
        return enrollment.status.value if enrollment else None

    @staticmethod
    def get_enrollment_progress(db: Session, enrollment_id: str) -> List[Progress]:
        """
        Get all progress records for an enrollment.

        Args:
            db: Database session
            enrollment_id: ID of the enrollment

        Returns:
            List of Progress objects
        """
        progress_records = db.query(Progress).filter(Progress.enrollment_id == enrollment_id).all()
        return progress_records

    @staticmethod
    def get_enrollment_statistics(db: Session, enrollment_id: str) -> Dict[str, Any]:
        """
        Get comprehensive statistics for an enrollment.

        Args:
            db: Database session
            enrollment_id: ID of the enrollment

        Returns:
            Dictionary with enrollment statistics
        """
        enrollment = EnrollmentService.get_enrollment_by_id_or_404(db, enrollment_id)

        # Get progress records
        progress_records = EnrollmentService.get_enrollment_progress(db, enrollment_id)

        # Calculate statistics
        total_progress = sum([pr.completion_percentage for pr in progress_records])
        avg_progress = total_progress / len(progress_records) if progress_records else 0.0

        completed_count = sum(1 for pr in progress_records if pr.completion_percentage == 100.0)
        in_progress_count = sum(1 for pr in progress_records if 0 < pr.completion_percentage < 100.0)

        # Get submissions for this enrollment (through progress -> activity -> submission)
        from backend.src.models.activity import Activity
        from backend.src.models.lesson import Lesson
        from backend.src.models.module import Module

        # Get all activities in the course associated with this enrollment
        course_activities = (
            db.query(Activity)
            .join(Lesson)
            .join(Module)
            .filter(Module.course_id == enrollment.course_id)
            .all()
        )

        # Get submissions for activities in this enrollment
        submission_count = (
            db.query(Submission)
            .join(Activity)
            .join(Lesson)
            .join(Module)
            .filter(and_(
                Submission.student_id == enrollment.student_id,
                Module.course_id == enrollment.course_id
            ))
            .count()
        )

        stats = {
            "enrollment_id": enrollment_id,
            "student_id": enrollment.student_id,
            "course_id": enrollment.course_id,
            "status": enrollment.status.value,
            "progress_percentage": enrollment.progress_percentage,
            "progress_records_count": len(progress_records),
            "average_progress": round(avg_progress, 2),
            "completed_count": completed_count,
            "in_progress_count": in_progress_count,
            "submission_count": submission_count,
            "enrollment_date": enrollment.enrollment_date.isoformat() if enrollment.enrollment_date else None,
            "start_date": enrollment.start_date.isoformat() if enrollment.start_date else None,
            "completion_date": enrollment.completion_date.isoformat() if enrollment.completion_date else None
        }

        return stats

    @staticmethod
    def get_enrollments_by_status(db: Session, status: str, skip: int = 0, limit: int = 100) -> List[Enrollment]:
        """
        Get enrollments filtered by status.

        Args:
            db: Database session
            status: Status to filter by
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Enrollment objects
        """
        try:
            status_enum = EnrollmentStatus(status.lower())
            enrollments = (
                db.query(Enrollment)
                .filter(Enrollment.status == status_enum)
                .offset(skip)
                .limit(limit)
                .all()
            )
            return enrollments
        except ValueError:
            raise handle_validation_error(f"Invalid status: {status}. Must be one of {[e.value for e in EnrollmentStatus]}")

    @staticmethod
    def get_enrollments_with_progress(db: Session, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get enrollments with their associated progress information.

        Args:
            db: Database session
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of dictionaries with enrollment and progress information
        """
        # Get enrollments with associated student and course information
        enrollment_data = (
            db.query(Enrollment, Student, Course)
            .join(Student, Enrollment.student_id == Student.id)
            .join(Course, Enrollment.course_id == Course.id)
            .offset(skip)
            .limit(limit)
            .all()
        )

        result = []
        for enrollment, student, course in enrollment_data:
            # Calculate overall progress in the course
            progress_records = (
                db.query(Progress)
                .filter(Progress.enrollment_id == enrollment.id)
                .all()
            )

            total_progress = sum([pr.completion_percentage for pr in progress_records])
            avg_progress = total_progress / len(progress_records) if progress_records else 0.0

            result.append({
                "enrollment": enrollment.to_dict(),
                "student": {
                    "id": student.id,
                    "email": student.email,
                    "first_name": student.first_name,
                    "last_name": student.last_name
                },
                "course": {
                    "id": course.id,
                    "title": course.title,
                    "status": course.status.value
                },
                "overall_progress": round(avg_progress, 2)
            })

        return result

    @staticmethod
    def update_enrollment_progress(db: Session, enrollment_id: str, new_progress: float) -> Optional[Enrollment]:
        """
        Update the overall progress of an enrollment based on progress in individual components.

        Args:
            db: Database session
            enrollment_id: ID of the enrollment to update
            new_progress: New progress percentage

        Returns:
            Updated Enrollment object if successful, None if enrollment not found
        """
        enrollment = EnrollmentService.get_enrollment_by_id(db, enrollment_id)
        if not enrollment:
            return None

        if not Enrollment.validate_progress_percentage(new_progress):
            raise handle_validation_error(f"Invalid progress percentage: {new_progress}. Must be between 0.0 and 100.0.")

        enrollment.progress_percentage = new_progress

        # Update status based on progress
        if new_progress == 100.0 and enrollment.status != EnrollmentStatus.COMPLETED:
            enrollment.status = EnrollmentStatus.COMPLETED
            enrollment.completion_date = func.now()
        elif new_progress > 0.0 and enrollment.status == EnrollmentStatus.ENROLLED:
            enrollment.status = EnrollmentStatus.IN_PROGRESS

        enrollment.updated_at = func.now()

        try:
            db.commit()
            db.refresh(enrollment)
            logger.info(f"Enrollment progress updated: {enrollment.id}, new progress: {new_progress}%")
            return enrollment
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error updating enrollment progress: {e}")
            raise handle_validation_error("Enrollment progress update failed.")


# Example usage and testing
if __name__ == "__main__":
    print("Enrollment Service initialized")
    # This would typically be tested through the API layer