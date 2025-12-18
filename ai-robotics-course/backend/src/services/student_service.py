"""
Student service for the AI Robotics Course Platform.

This module provides business logic for managing students, including
creation, retrieval, updating, and deletion of student entities.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import and_, or_, func
from backend.src.models.student import Student, StudentStatus
from backend.src.models.enrollment import Enrollment
from backend.src.models.progress import Progress
from backend.src.models.submission import Submission
from backend.src.models.grade import Grade
from backend.src.api.helpers import handle_validation_error, handle_not_found
from backend.src.middleware.auth import AuthMiddleware
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class StudentService:
    """Service class for handling student-related business logic."""

    @staticmethod
    def create_student(
        db: Session,
        email: str,
        first_name: str,
        last_name: str,
        student_id: Optional[str] = None,
        preferences: Optional[str] = None
    ) -> Student:
        """
        Create a new student.

        Args:
            db: Database session
            email: Student email
            first_name: Student first name
            last_name: Student last name
            student_id: Institutional student ID (optional)
            preferences: JSON string of user preferences (optional)

        Returns:
            Created Student object
        """
        # Validate inputs
        if not Student.validate_email(email):
            raise handle_validation_error(f"Invalid email format: {email}")

        if not Student.validate_name(first_name):
            raise handle_validation_error(f"Invalid first name: {first_name}. Name must be 1-100 characters.")

        if not Student.validate_name(last_name):
            raise handle_validation_error(f"Invalid last name: {last_name}. Name must be 1-100 characters.")

        if student_id and not Student.validate_student_id(student_id):
            raise handle_validation_error(f"Invalid student ID: {student_id}. Student ID must be under 100 characters.")

        # Check if email already exists
        existing_student = db.query(Student).filter(Student.email == email).first()
        if existing_student:
            raise handle_validation_error(f"Student with email {email} already exists.")

        # Check if student_id already exists (if provided)
        if student_id:
            existing_student_with_id = db.query(Student).filter(Student.student_id == student_id).first()
            if existing_student_with_id:
                raise handle_validation_error(f"Student with ID {student_id} already exists.")

        # Create student object
        student = Student(
            email=email,
            first_name=first_name,
            last_name=last_name,
            student_id=student_id,
            preferences=preferences,
            status=StudentStatus.ACTIVE
        )

        try:
            db.add(student)
            db.commit()
            db.refresh(student)
            logger.info(f"Student created successfully: {student.id}")
            return student
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error creating student: {e}")
            raise handle_validation_error("Student creation failed due to a database constraint violation.")

    @staticmethod
    def get_student_by_id(db: Session, student_id: str) -> Optional[Student]:
        """
        Retrieve a student by their ID.

        Args:
            db: Database session
            student_id: ID of the student to retrieve

        Returns:
            Student object if found, None otherwise
        """
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            logger.warning(f"Student not found: {student_id}")
            return None
        return student

    @staticmethod
    def get_student_by_id_or_404(db: Session, student_id: str, request_id: Optional[str] = None) -> Student:
        """
        Retrieve a student by their ID or raise a 404 error.

        Args:
            db: Database session
            student_id: ID of the student to retrieve
            request_id: Optional request identifier

        Returns:
            Student object if found

        Raises:
            HTTPException with 404 status if student not found
        """
        student = StudentService.get_student_by_id(db, student_id)
        if not student:
            raise handle_not_found("student", student_id, request_id)
        return student

    @staticmethod
    def get_student_by_email(db: Session, email: str) -> Optional[Student]:
        """
        Retrieve a student by their email.

        Args:
            db: Database session
            email: Email of the student to retrieve

        Returns:
            Student object if found, None otherwise
        """
        student = db.query(Student).filter(Student.email == email).first()
        if not student:
            logger.warning(f"Student not found with email: {email}")
            return None
        return student

    @staticmethod
    def get_all_students(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        status: Optional[str] = None,
        search_term: Optional[str] = None
    ) -> List[Student]:
        """
        Retrieve all students with optional filtering and pagination.

        Args:
            db: Database session
            skip: Number of records to skip
            limit: Maximum number of records to return
            status: Filter by student status
            search_term: Search term for first name, last name, or email

        Returns:
            List of Student objects
        """
        query = db.query(Student)

        # Apply status filter
        if status:
            try:
                status_enum = StudentStatus(status.lower())
                query = query.filter(Student.status == status_enum)
            except ValueError:
                raise handle_validation_error(f"Invalid status filter: {status}")

        # Apply search filter
        if search_term:
            query = query.filter(
                or_(
                    Student.first_name.ilike(f"%{search_term}%"),
                    Student.last_name.ilike(f"%{search_term}%"),
                    Student.email.ilike(f"%{search_term}%")
                )
            )

        # Apply pagination
        students = query.offset(skip).limit(limit).all()
        return students

    @staticmethod
    def update_student(
        db: Session,
        student_id: str,
        email: Optional[str] = None,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        student_id_new: Optional[str] = None,
        preferences: Optional[str] = None,
        status: Optional[str] = None
    ) -> Optional[Student]:
        """
        Update an existing student.

        Args:
            db: Database session
            student_id: ID of the student to update
            email: New email (optional)
            first_name: New first name (optional)
            last_name: New last name (optional)
            student_id_new: New institutional student ID (optional)
            preferences: New preferences (optional)
            status: New status (optional)

        Returns:
            Updated Student object if successful, None if student not found
        """
        student = StudentService.get_student_by_id(db, student_id)
        if not student:
            return None

        # Update fields if provided
        if email is not None:
            if not Student.validate_email(email):
                raise handle_validation_error(f"Invalid email format: {email}")
            # Check if email already exists for another student
            existing_student = db.query(Student).filter(
                and_(Student.email == email, Student.id != student_id)
            ).first()
            if existing_student:
                raise handle_validation_error(f"Student with email {email} already exists.")
            student.email = email

        if first_name is not None:
            if not Student.validate_name(first_name):
                raise handle_validation_error(f"Invalid first name: {first_name}. Name must be 1-100 characters.")
            student.first_name = first_name

        if last_name is not None:
            if not Student.validate_name(last_name):
                raise handle_validation_error(f"Invalid last name: {last_name}. Name must be 1-100 characters.")
            student.last_name = last_name

        if student_id_new is not None:
            if not Student.validate_student_id(student_id_new):
                raise handle_validation_error(f"Invalid student ID: {student_id_new}. Student ID must be under 100 characters.")
            # Check if student ID already exists for another student
            existing_student = db.query(Student).filter(
                and_(Student.student_id == student_id_new, Student.id != student_id)
            ).first()
            if existing_student:
                raise handle_validation_error(f"Student with ID {student_id_new} already exists.")
            student.student_id = student_id_new

        if preferences is not None:
            student.preferences = preferences

        if status is not None:
            try:
                status_enum = StudentStatus(status.lower())
                student.status = status_enum
            except ValueError:
                raise handle_validation_error(f"Invalid status: {status}. Must be one of {[e.value for e in StudentStatus]}")

        # Update the timestamp
        student.updated_at = func.now()

        try:
            db.commit()
            db.refresh(student)
            logger.info(f"Student updated successfully: {student.id}")
            return student
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error updating student: {e}")
            raise handle_validation_error("Student update failed due to a database constraint violation.")

    @staticmethod
    def delete_student(db: Session, student_id: str) -> bool:
        """
        Delete a student by their ID.

        Args:
            db: Database session
            student_id: ID of the student to delete

        Returns:
            True if student was deleted, False if student was not found
        """
        student = StudentService.get_student_by_id(db, student_id)
        if not student:
            return False

        try:
            db.delete(student)
            db.commit()
            logger.info(f"Student deleted successfully: {student_id}")
            return True
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error deleting student: {e}")
            raise handle_validation_error("Student deletion failed due to existing dependencies.")

    @staticmethod
    def get_student_enrollments(db: Session, student_id: str) -> List[Enrollment]:
        """
        Get all enrollments for a student.

        Args:
            db: Database session
            student_id: ID of the student

        Returns:
            List of Enrollment objects
        """
        enrollments = db.query(Enrollment).filter(Enrollment.student_id == student_id).all()
        return enrollments

    @staticmethod
    def get_student_progress(db: Session, student_id: str) -> List[Progress]:
        """
        Get all progress records for a student.

        Args:
            db: Database session
            student_id: ID of the student

        Returns:
            List of Progress objects
        """
        progress_records = (
            db.query(Progress)
            .join(Enrollment)
            .filter(Enrollment.student_id == student_id)
            .all()
        )
        return progress_records

    @staticmethod
    def get_student_submissions(db: Session, student_id: str) -> List[Submission]:
        """
        Get all submissions for a student.

        Args:
            db: Database session
            student_id: ID of the student

        Returns:
            List of Submission objects
        """
        submissions = db.query(Submission).filter(Submission.student_id == student_id).all()
        return submissions

    @staticmethod
    def get_student_grades(db: Session, student_id: str) -> List[Grade]:
        """
        Get all grades for a student.

        Args:
            db: Database session
            student_id: ID of the student

        Returns:
            List of Grade objects
        """
        grades = db.query(Grade).filter(Grade.student_id == student_id).all()
        return grades

    @staticmethod
    def get_student_courses(db: Session, student_id: str) -> List[Dict[str, Any]]:
        """
        Get all courses a student is enrolled in with progress information.

        Args:
            db: Database session
            student_id: ID of the student

        Returns:
            List of dictionaries with course and enrollment information
        """
        from backend.src.models.course import Course

        course_data = (
            db.query(Course, Enrollment)
            .join(Enrollment, Course.id == Enrollment.course_id)
            .filter(Enrollment.student_id == student_id)
            .all()
        )

        result = []
        for course, enrollment in course_data:
            # Calculate overall progress in the course
            progress_records = (
                db.query(Progress)
                .join(Enrollment, Progress.enrollment_id == Enrollment.id)
                .filter(Enrollment.student_id == student_id, Enrollment.course_id == course.id)
                .all()
            )

            total_progress = sum([pr.completion_percentage for pr in progress_records])
            avg_progress = total_progress / len(progress_records) if progress_records else 0.0

            result.append({
                "course": course.to_dict(),
                "enrollment": enrollment.to_dict(),
                "overall_progress": round(avg_progress, 2)
            })

        return result

    @staticmethod
    def activate_student(db: Session, student_id: str) -> Optional[Student]:
        """
        Activate a student account.

        Args:
            db: Database session
            student_id: ID of the student to activate

        Returns:
            Updated Student object if successful, None if student not found
        """
        student = StudentService.get_student_by_id(db, student_id)
        if not student:
            return None

        student.status = StudentStatus.ACTIVE
        student.updated_at = func.now()

        try:
            db.commit()
            db.refresh(student)
            logger.info(f"Student activated: {student.id}")
            return student
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error activating student: {e}")
            raise handle_validation_error("Student activation failed.")

    @staticmethod
    def deactivate_student(db: Session, student_id: str) -> Optional[Student]:
        """
        Deactivate a student account.

        Args:
            db: Database session
            student_id: ID of the student to deactivate

        Returns:
            Updated Student object if successful, None if student not found
        """
        student = StudentService.get_student_by_id(db, student_id)
        if not student:
            return None

        student.status = StudentStatus.INACTIVE
        student.updated_at = func.now()

        try:
            db.commit()
            db.refresh(student)
            logger.info(f"Student deactivated: {student.id}")
            return student
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error deactivating student: {e}")
            raise handle_validation_error("Student deactivation failed.")

    @staticmethod
    def get_student_statistics(db: Session, student_id: str) -> Dict[str, Any]:
        """
        Get comprehensive statistics for a student.

        Args:
            db: Database session
            student_id: ID of the student

        Returns:
            Dictionary with student statistics
        """
        student = StudentService.get_student_by_id_or_404(db, student_id)

        # Get enrollment count
        enrollment_count = db.query(Enrollment).filter(Enrollment.student_id == student_id).count()

        # Get progress records
        progress_records = StudentService.get_student_progress(db, student_id)

        # Calculate overall progress
        total_progress = sum([pr.completion_percentage for pr in progress_records])
        avg_progress = total_progress / len(progress_records) if progress_records else 0.0

        # Count completed items
        completed_count = sum(1 for pr in progress_records if pr.completion_percentage == 100.0)

        # Get submission count
        submission_count = db.query(Submission).filter(Submission.student_id == student_id).count()

        # Get grade count and average
        grades = StudentService.get_student_grades(db, student_id)
        grade_count = len(grades)
        avg_grade = sum([g.percentage for g in grades]) / grade_count if grades else 0.0

        stats = {
            "student_id": student_id,
            "enrollment_count": enrollment_count,
            "progress_count": len(progress_records),
            "average_progress": round(avg_progress, 2),
            "completed_count": completed_count,
            "submission_count": submission_count,
            "grade_count": grade_count,
            "average_grade": round(avg_grade, 2),
            "account_status": student.status.value
        }

        return stats

    @staticmethod
    def search_students(db: Session, search_term: str, skip: int = 0, limit: int = 100) -> List[Student]:
        """
        Search for students by first name, last name, or email.

        Args:
            db: Database session
            search_term: Term to search for
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Student objects matching the search term
        """
        students = (
            db.query(Student)
            .filter(
                or_(
                    Student.first_name.ilike(f"%{search_term}%"),
                    Student.last_name.ilike(f"%{search_term}%"),
                    Student.email.ilike(f"%{search_term}%")
                )
            )
            .offset(skip)
            .limit(limit)
            .all()
        )
        return students

    @staticmethod
    def get_students_by_status(db: Session, status: str, skip: int = 0, limit: int = 100) -> List[Student]:
        """
        Get students filtered by status.

        Args:
            db: Database session
            status: Status to filter by
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Student objects
        """
        try:
            status_enum = StudentStatus(status.lower())
            students = (
                db.query(Student)
                .filter(Student.status == status_enum)
                .offset(skip)
                .limit(limit)
                .all()
            )
            return students
        except ValueError:
            raise handle_validation_error(f"Invalid status: {status}. Must be one of {[e.value for e in StudentStatus]}")


# Example usage and testing
if __name__ == "__main__":
    print("Student Service initialized")
    # This would typically be tested through the API layer