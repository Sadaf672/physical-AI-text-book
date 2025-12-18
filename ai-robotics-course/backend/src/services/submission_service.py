"""
Submission service for the AI Robotics Course Platform.

This module provides business logic for managing student submissions, including
creation, retrieval, updating, and deletion of submission entities.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import and_, or_, func
from backend.src.models.submission import Submission, SubmissionType, SubmissionStatus
from backend.src.models.activity import Activity
from backend.src.models.student import Student
from backend.src.models.lesson import Lesson
from backend.src.models.module import Module
from backend.src.models.course import Course
from backend.src.models.grade import Grade
from backend.src.api.helpers import handle_validation_error, handle_not_found
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SubmissionService:
    """Service class for handling submission-related business logic."""

    @staticmethod
    def create_submission(
        db: Session,
        activity_id: str,
        student_id: str,
        submission_type: str,
        content: str,
        grade_id: Optional[str] = None
    ) -> Submission:
        """
        Create a new submission.

        Args:
            db: Database session
            activity_id: ID of the activity
            student_id: ID of the student
            submission_type: Type of submission (code, file, simulation_result, hardware_data)
            content: Submission content (could be code, file path, JSON data, etc.)
            grade_id: ID of the grade for this submission (optional)

        Returns:
            Created Submission object
        """
        # Validate inputs
        if not Submission.validate_content(content):
            raise handle_validation_error("Submission content is required.")

        # Validate submission type
        try:
            submission_type_enum = SubmissionType(submission_type.lower())
        except ValueError:
            raise handle_validation_error(f"Invalid submission type: {submission_type}. Must be one of {[e.value for e in SubmissionType]}")

        # Verify activity exists
        activity = db.query(Activity).filter(Activity.id == activity_id).first()
        if not activity:
            raise handle_not_found("activity", activity_id)

        # Verify student exists
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise handle_not_found("student", student_id)

        # Verify grade exists if provided
        if grade_id:
            grade = db.query(Grade).filter(Grade.id == grade_id).first()
            if not grade:
                raise handle_not_found("grade", grade_id)

        # Create submission object
        submission = Submission(
            activity_id=activity_id,
            student_id=student_id,
            submission_type=submission_type_enum,
            content=content,
            grade_id=grade_id
        )

        try:
            db.add(submission)
            db.commit()
            db.refresh(submission)
            logger.info(f"Submission created successfully: {submission.id}")
            return submission
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error creating submission: {e}")
            raise handle_validation_error("Submission creation failed due to a database constraint violation.")

    @staticmethod
    def get_submission_by_id(db: Session, submission_id: str) -> Optional[Submission]:
        """
        Retrieve a submission by its ID.

        Args:
            db: Database session
            submission_id: ID of the submission to retrieve

        Returns:
            Submission object if found, None otherwise
        """
        submission = db.query(Submission).filter(Submission.id == submission_id).first()
        if not submission:
            logger.warning(f"Submission not found: {submission_id}")
            return None
        return submission

    @staticmethod
    def get_submission_by_id_or_404(db: Session, submission_id: str, request_id: Optional[str] = None) -> Submission:
        """
        Retrieve a submission by its ID or raise a 404 error.

        Args:
            db: Database session
            submission_id: ID of the submission to retrieve
            request_id: Optional request identifier

        Returns:
            Submission object if found

        Raises:
            HTTPException with 404 status if submission not found
        """
        submission = SubmissionService.get_submission_by_id(db, submission_id)
        if not submission:
            raise handle_not_found("submission", submission_id, request_id)
        return submission

    @staticmethod
    def get_submissions_by_activity(db: Session, activity_id: str, skip: int = 0, limit: int = 100) -> List[Submission]:
        """
        Retrieve all submissions for a specific activity.

        Args:
            db: Database session
            activity_id: ID of the activity
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Submission objects
        """
        submissions = (
            db.query(Submission)
            .filter(Submission.activity_id == activity_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
        return submissions

    @staticmethod
    def get_submissions_by_student(db: Session, student_id: str, skip: int = 0, limit: int = 100) -> List[Submission]:
        """
        Retrieve all submissions for a specific student.

        Args:
            db: Database session
            student_id: ID of the student
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Submission objects
        """
        submissions = (
            db.query(Submission)
            .filter(Submission.student_id == student_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
        return submissions

    @staticmethod
    def get_submissions_by_student_and_activity(db: Session, student_id: str, activity_id: str) -> List[Submission]:
        """
        Retrieve all submissions for a specific student and activity.

        Args:
            db: Database session
            student_id: ID of the student
            activity_id: ID of the activity

        Returns:
            List of Submission objects
        """
        submissions = (
            db.query(Submission)
            .filter(and_(Submission.student_id == student_id, Submission.activity_id == activity_id))
            .all()
        )
        return submissions

    @staticmethod
    def get_latest_submission_by_student_and_activity(db: Session, student_id: str, activity_id: str) -> Optional[Submission]:
        """
        Retrieve the latest submission for a specific student and activity.

        Args:
            db: Database session
            student_id: ID of the student
            activity_id: ID of the activity

        Returns:
            Latest Submission object if found, None otherwise
        """
        submission = (
            db.query(Submission)
            .filter(and_(Submission.student_id == student_id, Submission.activity_id == activity_id))
            .order_by(Submission.submitted_at.desc())
            .first()
        )
        return submission

    @staticmethod
    def update_submission(
        db: Session,
        submission_id: str,
        content: Optional[str] = None,
        status: Optional[str] = None,
        feedback: Optional[str] = None,
        grade_id: Optional[str] = None
    ) -> Optional[Submission]:
        """
        Update an existing submission.

        Args:
            db: Database session
            submission_id: ID of the submission to update
            content: New submission content (optional)
            status: New submission status (optional)
            feedback: New feedback (optional)
            grade_id: New grade ID (optional)

        Returns:
            Updated Submission object if successful, None if submission not found
        """
        submission = SubmissionService.get_submission_by_id(db, submission_id)
        if not submission:
            return None

        # Update fields if provided
        if content is not None:
            if not Submission.validate_content(content):
                raise handle_validation_error("Submission content is required.")
            submission.content = content

        if status is not None:
            try:
                status_enum = SubmissionStatus(status.lower())
                submission.status = status_enum
            except ValueError:
                raise handle_validation_error(f"Invalid status: {status}. Must be one of {[e.value for e in SubmissionStatus]}")

        if feedback is not None:
            submission.feedback = feedback

        if grade_id is not None:
            # Verify grade exists
            grade = db.query(Grade).filter(Grade.id == grade_id).first()
            if not grade:
                raise handle_not_found("grade", grade_id)
            submission.grade_id = grade_id

        # Update the timestamp
        submission.updated_at = func.now()

        try:
            db.commit()
            db.refresh(submission)
            logger.info(f"Submission updated successfully: {submission.id}")
            return submission
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error updating submission: {e}")
            raise handle_validation_error("Submission update failed due to a database constraint violation.")

    @staticmethod
    def delete_submission(db: Session, submission_id: str) -> bool:
        """
        Delete a submission by its ID.

        Args:
            db: Database session
            submission_id: ID of the submission to delete

        Returns:
            True if submission was deleted, False if submission was not found
        """
        submission = SubmissionService.get_submission_by_id(db, submission_id)
        if not submission:
            return False

        try:
            db.delete(submission)
            db.commit()
            logger.info(f"Submission deleted successfully: {submission_id}")
            return True
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error deleting submission: {e}")
            raise handle_validation_error("Submission deletion failed due to existing dependencies.")

    @staticmethod
    def mark_submission_as_graded(db: Session, submission_id: str, feedback: Optional[str] = None) -> Optional[Submission]:
        """
        Mark a submission as graded.

        Args:
            db: Database session
            submission_id: ID of the submission to update
            feedback: Feedback to add (optional)

        Returns:
            Updated Submission object if successful, None if submission not found
        """
        submission = SubmissionService.get_submission_by_id(db, submission_id)
        if not submission:
            return None

        submission.status = SubmissionStatus.GRADED
        if feedback:
            submission.feedback = feedback

        try:
            db.commit()
            db.refresh(submission)
            logger.info(f"Submission marked as graded: {submission.id}")
            return submission
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error marking submission as graded: {e}")
            raise handle_validation_error("Submission grading failed.")

    @staticmethod
    def mark_submission_as_returned(db: Session, submission_id: str, feedback: Optional[str] = None) -> Optional[Submission]:
        """
        Mark a submission as returned to student.

        Args:
            db: Database session
            submission_id: ID of the submission to update
            feedback: Feedback to add (optional)

        Returns:
            Updated Submission object if successful, None if submission not found
        """
        submission = SubmissionService.get_submission_by_id(db, submission_id)
        if not submission:
            return None

        submission.status = SubmissionStatus.RETURNED
        if feedback:
            submission.feedback = feedback

        try:
            db.commit()
            db.refresh(submission)
            logger.info(f"Submission marked as returned: {submission.id}")
            return submission
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error marking submission as returned: {e}")
            raise handle_validation_error("Submission return failed.")

    @staticmethod
    def get_submission_with_grade(db: Session, submission_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a submission with its related grade information.

        Args:
            db: Database session
            submission_id: ID of the submission

        Returns:
            Dictionary with submission and grade information
        """
        submission = SubmissionService.get_submission_by_id(db, submission_id)
        if not submission:
            return None

        grade = None
        if submission.grade_id:
            grade = db.query(Grade).filter(Grade.id == submission.grade_id).first()

        return {
            "submission": submission.to_dict(),
            "grade": grade.to_dict() if grade else None
        }

    @staticmethod
    def get_submissions_with_grades(db: Session, activity_id: str) -> List[Dict[str, Any]]:
        """
        Get all submissions for an activity with their related grade information.

        Args:
            db: Database session
            activity_id: ID of the activity

        Returns:
            List of dictionaries with submission and grade information
        """
        submissions = SubmissionService.get_submissions_by_activity(db, activity_id)

        result = []
        for submission in submissions:
            grade = None
            if submission.grade_id:
                grade = db.query(Grade).filter(Grade.id == submission.grade_id).first()

            student = db.query(Student).filter(Student.id == submission.student_id).first()

            result.append({
                "submission": submission.to_dict(),
                "grade": grade.to_dict() if grade else None,
                "student": {
                    "id": student.id,
                    "email": student.email,
                    "first_name": student.first_name,
                    "last_name": student.last_name
                } if student else None
            })

        return result

    @staticmethod
    def get_submission_statistics(db: Session, submission_id: str) -> Dict[str, Any]:
        """
        Get comprehensive statistics for a submission.

        Args:
            db: Database session
            submission_id: ID of the submission

        Returns:
            Dictionary with submission statistics
        """
        submission = SubmissionService.get_submission_by_id_or_404(db, submission_id)

        # Get related activity and lesson information
        activity = db.query(Activity).filter(Activity.id == submission.activity_id).first()
        lesson = db.query(Lesson).filter(Lesson.id == activity.lesson_id).first() if activity else None
        module = db.query(Module).filter(Module.id == lesson.module_id).first() if lesson else None
        course = db.query(Course).filter(Course.id == module.course_id).first() if module else None

        # Get related student information
        student = db.query(Student).filter(Student.id == submission.student_id).first()

        # Get related grade information
        grade = None
        if submission.grade_id:
            grade = db.query(Grade).filter(Grade.id == submission.grade_id).first()

        stats = {
            "submission_id": submission.id,
            "activity_id": submission.activity_id,
            "student_id": submission.student_id,
            "submission_type": submission.submission_type.value,
            "status": submission.status.value,
            "submitted_at": submission.submitted_at.isoformat() if submission.submitted_at else None,
            "feedback": submission.feedback,
            "grade_id": submission.grade_id,
            "created_at": submission.created_at.isoformat() if submission.created_at else None,
            "updated_at": submission.updated_at.isoformat() if submission.updated_at else None,
            "activity": {
                "id": activity.id,
                "title": activity.title,
                "type": activity.activity_type.value
            } if activity else None,
            "lesson": {
                "id": lesson.id,
                "title": lesson.title
            } if lesson else None,
            "module": {
                "id": module.id,
                "title": module.title
            } if module else None,
            "course": {
                "id": course.id,
                "title": course.title
            } if course else None,
            "student": {
                "id": student.id,
                "email": student.email,
                "first_name": student.first_name,
                "last_name": student.last_name
            } if student else None,
            "grade": grade.to_dict() if grade else None
        }

        return stats

    @staticmethod
    def get_student_activity_submissions(db: Session, student_id: str, activity_id: str) -> List[Submission]:
        """
        Get all submissions by a student for a specific activity.

        Args:
            db: Database session
            student_id: ID of the student
            activity_id: ID of the activity

        Returns:
            List of Submission objects
        """
        submissions = (
            db.query(Submission)
            .filter(and_(Submission.student_id == student_id, Submission.activity_id == activity_id))
            .order_by(Submission.submitted_at.desc())
            .all()
        )
        return submissions

    @staticmethod
    def get_submissions_by_status(db: Session, status: str, skip: int = 0, limit: int = 100) -> List[Submission]:
        """
        Get submissions filtered by status.

        Args:
            db: Database session
            status: Status to filter by
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Submission objects
        """
        try:
            status_enum = SubmissionStatus(status.lower())
            submissions = (
                db.query(Submission)
                .filter(Submission.status == status_enum)
                .offset(skip)
                .limit(limit)
                .all()
            )
            return submissions
        except ValueError:
            raise handle_validation_error(f"Invalid status: {status}. Must be one of {[e.value for e in SubmissionStatus]}")

    @staticmethod
    def get_submissions_by_type(db: Session, submission_type: str, skip: int = 0, limit: int = 100) -> List[Submission]:
        """
        Get submissions filtered by type.

        Args:
            db: Database session
            submission_type: Type to filter by
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Submission objects
        """
        try:
            submission_type_enum = SubmissionType(submission_type.lower())
            submissions = (
                db.query(Submission)
                .filter(Submission.submission_type == submission_type_enum)
                .offset(skip)
                .limit(limit)
                .all()
            )
            return submissions
        except ValueError:
            raise handle_validation_error(f"Invalid submission type: {submission_type}. Must be one of {[e.value for e in SubmissionType]}")


# Example usage and testing
if __name__ == "__main__":
    print("Submission Service initialized")
    # This would typically be tested through the API layer