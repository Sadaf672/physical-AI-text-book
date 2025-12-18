"""
Assessment service for the AI Robotics Course Platform.

This module provides business logic for managing course assessments, including
creation, retrieval, updating, and deletion of assessment entities.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import and_, or_, func
from backend.src.models.assessment import Assessment, AssessmentType
from backend.src.models.lesson import Lesson
from backend.src.models.module import Module
from backend.src.models.course import Course
from backend.src.models.grade import Grade
from backend.src.models.student import Student
from backend.src.api.helpers import handle_validation_error, handle_not_found
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AssessmentService:
    """Service class for handling assessment-related business logic."""

    @staticmethod
    def create_assessment(
        db: Session,
        lesson_id: str,
        title: str,
        assessment_type: str,
        questions: str,
        passing_score: int = 70,
        time_limit: Optional[int] = None
    ) -> Assessment:
        """
        Create a new assessment.

        Args:
            db: Database session
            lesson_id: ID of the lesson this assessment belongs to
            title: Assessment title
            assessment_type: Type of assessment (quiz, project, simulation_task, hardware_task)
            questions: JSON string with questions and answers
            passing_score: Minimum score required to pass (default: 70)
            time_limit: Time limit in minutes (optional)

        Returns:
            Created Assessment object
        """
        # Validate inputs
        if not Assessment.validate_title(title):
            raise handle_validation_error(f"Invalid assessment title: {title}. Title must be 1-200 characters.")

        if not Assessment.validate_questions(questions):
            raise handle_validation_error("Invalid questions JSON format. Must be a valid array.")

        if not Assessment.validate_passing_score(passing_score):
            raise handle_validation_error(f"Invalid passing score: {passing_score}. Must be between 0 and 100.")

        if time_limit is not None and not Assessment.validate_time_limit(time_limit):
            raise handle_validation_error(f"Invalid time limit: {time_limit}. Must be positive.")

        # Validate assessment type
        try:
            assessment_type_enum = AssessmentType(assessment_type.lower())
        except ValueError:
            raise handle_validation_error(f"Invalid assessment type: {assessment_type}. Must be one of {[e.value for e in AssessmentType]}")

        # Verify lesson exists
        lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
        if not lesson:
            raise handle_not_found("lesson", lesson_id)

        # Create assessment object
        assessment = Assessment(
            lesson_id=lesson_id,
            title=title,
            assessment_type=assessment_type_enum,
            questions=questions,
            passing_score=passing_score,
            time_limit=time_limit
        )

        try:
            db.add(assessment)
            db.commit()
            db.refresh(assessment)
            logger.info(f"Assessment created successfully: {assessment.id}")
            return assessment
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error creating assessment: {e}")
            raise handle_validation_error("Assessment creation failed due to a database constraint violation.")

    @staticmethod
    def get_assessment_by_id(db: Session, assessment_id: str) -> Optional[Assessment]:
        """
        Retrieve an assessment by its ID.

        Args:
            db: Database session
            assessment_id: ID of the assessment to retrieve

        Returns:
            Assessment object if found, None otherwise
        """
        assessment = db.query(Assessment).filter(Assessment.id == assessment_id).first()
        if not assessment:
            logger.warning(f"Assessment not found: {assessment_id}")
            return None
        return assessment

    @staticmethod
    def get_assessment_by_id_or_404(db: Session, assessment_id: str, request_id: Optional[str] = None) -> Assessment:
        """
        Retrieve an assessment by its ID or raise a 404 error.

        Args:
            db: Database session
            assessment_id: ID of the assessment to retrieve
            request_id: Optional request identifier

        Returns:
            Assessment object if found

        Raises:
            HTTPException with 404 status if assessment not found
        """
        assessment = AssessmentService.get_assessment_by_id(db, assessment_id)
        if not assessment:
            raise handle_not_found("assessment", assessment_id, request_id)
        return assessment

    @staticmethod
    def get_assessments_by_lesson(db: Session, lesson_id: str, skip: int = 0, limit: int = 100) -> List[Assessment]:
        """
        Retrieve all assessments for a specific lesson.

        Args:
            db: Database session
            lesson_id: ID of the lesson
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Assessment objects
        """
        assessments = (
            db.query(Assessment)
            .filter(Assessment.lesson_id == lesson_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
        return assessments

    @staticmethod
    def get_assessments_by_module(db: Session, module_id: str, skip: int = 0, limit: int = 100) -> List[Assessment]:
        """
        Retrieve all assessments for a specific module (through lessons).

        Args:
            db: Database session
            module_id: ID of the module
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Assessment objects
        """
        assessments = (
            db.query(Assessment)
            .join(Lesson)
            .filter(Lesson.module_id == module_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
        return assessments

    @staticmethod
    def get_assessments_by_course(db: Session, course_id: str, skip: int = 0, limit: int = 100) -> List[Assessment]:
        """
        Retrieve all assessments for a specific course (through modules and lessons).

        Args:
            db: Database session
            course_id: ID of the course
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Assessment objects
        """
        assessments = (
            db.query(Assessment)
            .join(Lesson)
            .join(Module)
            .filter(Module.course_id == course_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
        return assessments

    @staticmethod
    def update_assessment(
        db: Session,
        assessment_id: str,
        title: Optional[str] = None,
        assessment_type: Optional[str] = None,
        questions: Optional[str] = None,
        passing_score: Optional[int] = None,
        time_limit: Optional[int] = None
    ) -> Optional[Assessment]:
        """
        Update an existing assessment.

        Args:
            db: Database session
            assessment_id: ID of the assessment to update
            title: New assessment title (optional)
            assessment_type: New assessment type (optional)
            questions: New questions JSON (optional)
            passing_score: New passing score (optional)
            time_limit: New time limit (optional)

        Returns:
            Updated Assessment object if successful, None if assessment not found
        """
        assessment = AssessmentService.get_assessment_by_id(db, assessment_id)
        if not assessment:
            return None

        # Update fields if provided
        if title is not None:
            if not Assessment.validate_title(title):
                raise handle_validation_error(f"Invalid assessment title: {title}. Title must be 1-200 characters.")
            assessment.title = title

        if assessment_type is not None:
            try:
                assessment_type_enum = AssessmentType(assessment_type.lower())
                assessment.assessment_type = assessment_type_enum
            except ValueError:
                raise handle_validation_error(f"Invalid assessment type: {assessment_type}. Must be one of {[e.value for e in AssessmentType]}")

        if questions is not None:
            if not Assessment.validate_questions(questions):
                raise handle_validation_error("Invalid questions JSON format. Must be a valid array.")
            assessment.questions = questions

        if passing_score is not None:
            if not Assessment.validate_passing_score(passing_score):
                raise handle_validation_error(f"Invalid passing score: {passing_score}. Must be between 0 and 100.")
            assessment.passing_score = passing_score

        if time_limit is not None:
            if time_limit is not None and not Assessment.validate_time_limit(time_limit):
                raise handle_validation_error(f"Invalid time limit: {time_limit}. Must be positive.")
            assessment.time_limit = time_limit

        # Update the timestamp
        assessment.updated_at = func.now()

        try:
            db.commit()
            db.refresh(assessment)
            logger.info(f"Assessment updated successfully: {assessment.id}")
            return assessment
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error updating assessment: {e}")
            raise handle_validation_error("Assessment update failed due to a database constraint violation.")

    @staticmethod
    def delete_assessment(db: Session, assessment_id: str) -> bool:
        """
        Delete an assessment by its ID.

        Args:
            db: Database session
            assessment_id: ID of the assessment to delete

        Returns:
            True if assessment was deleted, False if assessment was not found
        """
        assessment = AssessmentService.get_assessment_by_id(db, assessment_id)
        if not assessment:
            return False

        try:
            db.delete(assessment)
            db.commit()
            logger.info(f"Assessment deleted successfully: {assessment_id}")
            return True
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error deleting assessment: {e}")
            raise handle_validation_error("Assessment deletion failed due to existing dependencies.")

    @staticmethod
    def get_assessment_grades(db: Session, assessment_id: str) -> List[Grade]:
        """
        Get all grades for an assessment.

        Args:
            db: Database session
            assessment_id: ID of the assessment

        Returns:
            List of Grade objects
        """
        grades = db.query(Grade).filter(Grade.assessment_id == assessment_id).all()
        return grades

    @staticmethod
    def get_assessment_statistics(db: Session, assessment_id: str) -> Dict[str, Any]:
        """
        Get comprehensive statistics for an assessment.

        Args:
            db: Database session
            assessment_id: ID of the assessment

        Returns:
            Dictionary with assessment statistics
        """
        assessment = AssessmentService.get_assessment_by_id_or_404(db, assessment_id)

        # Get all grades for this assessment
        grades = AssessmentService.get_assessment_grades(db, assessment_id)
        grade_count = len(grades)

        if grades:
            total_score = sum([g.score for g in grades])
            avg_score = total_score / grade_count

            # Calculate pass/fail counts
            passing_grades = [g for g in grades if g.is_passing(assessment.passing_score)]
            pass_count = len(passing_grades)
            fail_count = grade_count - pass_count

            # Calculate min/max scores
            scores = [g.score for g in grades]
            min_score = min(scores)
            max_score = max(scores)
        else:
            avg_score = 0.0
            pass_count = 0
            fail_count = 0
            min_score = 0.0
            max_score = 0.0

        stats = {
            "assessment_id": assessment.id,
            "title": assessment.title,
            "assessment_type": assessment.assessment_type.value,
            "passing_score": assessment.passing_score,
            "time_limit": assessment.time_limit,
            "question_count": len(assessment.questions.split(",")) if assessment.questions else 0,  # Simplified
            "grade_count": grade_count,
            "average_score": round(avg_score, 2),
            "pass_count": pass_count,
            "fail_count": fail_count,
            "pass_rate": round((pass_count / grade_count * 100) if grade_count > 0 else 0, 2),
            "min_score": min_score,
            "max_score": max_score,
            "created_at": assessment.created_at.isoformat() if assessment.created_at else None,
            "updated_at": assessment.updated_at.isoformat() if assessment.updated_at else None
        }

        return stats

    @staticmethod
    def get_assessments_by_type(db: Session, assessment_type: str, skip: int = 0, limit: int = 100) -> List[Assessment]:
        """
        Get assessments filtered by type.

        Args:
            db: Database session
            assessment_type: Type to filter by
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Assessment objects
        """
        try:
            assessment_type_enum = AssessmentType(assessment_type.lower())
            assessments = (
                db.query(Assessment)
                .filter(Assessment.assessment_type == assessment_type_enum)
                .offset(skip)
                .limit(limit)
                .all()
            )
            return assessments
        except ValueError:
            raise handle_validation_error(f"Invalid assessment type: {assessment_type}. Must be one of {[e.value for e in AssessmentType]}")

    @staticmethod
    def search_assessments(db: Session, search_term: str, skip: int = 0, limit: int = 100) -> List[Assessment]:
        """
        Search for assessments by title.

        Args:
            db: Database session
            search_term: Term to search for
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Assessment objects matching the search term
        """
        assessments = (
            db.query(Assessment)
            .filter(Assessment.title.ilike(f"%{search_term}%"))
            .offset(skip)
            .limit(limit)
            .all()
        )
        return assessments

    @staticmethod
    def get_assessment_with_grades(db: Session, assessment_id: str, skip: int = 0, limit: int = 100) -> Dict[str, Any]:
        """
        Get an assessment with its related grades.

        Args:
            db: Database session
            assessment_id: ID of the assessment
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            Dictionary with assessment data and related grades
        """
        assessment = AssessmentService.get_assessment_by_id_or_404(db, assessment_id)

        # Get grades for this assessment with student information
        grade_data = (
            db.query(Grade, Student)
            .join(Student, Grade.student_id == Student.id)
            .filter(Grade.assessment_id == assessment_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

        grades_with_students = []
        for grade, student in grade_data:
            grades_with_students.append({
                "grade": grade.to_dict(),
                "student": {
                    "id": student.id,
                    "email": student.email,
                    "first_name": student.first_name,
                    "last_name": student.last_name
                }
            })

        return {
            "assessment": assessment.to_dict(),
            "grades": grades_with_students,
            "total_grades": len(grades_with_students)
        }

    @staticmethod
    def get_student_assessment_status(db: Session, student_id: str, assessment_id: str) -> Dict[str, Any]:
        """
        Get the status of a student's attempt at an assessment.

        Args:
            db: Database session
            student_id: ID of the student
            assessment_id: ID of the assessment

        Returns:
            Dictionary with assessment status information
        """
        # Check if student has a grade for this assessment
        grade = (
            db.query(Grade)
            .filter(and_(Grade.student_id == student_id, Grade.assessment_id == assessment_id))
            .first()
        )

        assessment = AssessmentService.get_assessment_by_id_or_404(db, assessment_id)

        status = {
            "student_id": student_id,
            "assessment_id": assessment_id,
            "assessment_title": assessment.title,
            "has_grade": grade is not None,
            "score": grade.score if grade else None,
            "passing_score": assessment.passing_score,
            "is_passing": grade.is_passing(assessment.passing_score) if grade else False,
            "graded_at": grade.graded_at.isoformat() if grade and grade.graded_at else None,
            "attempts": 1 if grade else 0  # Simplified - in a real system, you might track multiple attempts
        }

        return status

    @staticmethod
    def get_assessment_navigation(db: Session, assessment_id: str) -> Dict[str, Optional[str]]:
        """
        Get navigation information for an assessment (previous and next assessments in the lesson).

        Args:
            db: Database session
            assessment_id: ID of the current assessment

        Returns:
            Dictionary with previous and next assessment IDs
        """
        current_assessment = AssessmentService.get_assessment_by_id_or_404(db, assessment_id)

        # Get all assessments in the same lesson, ordered by creation date
        assessments_in_lesson = (
            db.query(Assessment)
            .filter(Assessment.lesson_id == current_assessment.lesson_id)
            .order_by(Assessment.created_at)
            .all()
        )

        current_index = None
        for i, assessment in enumerate(assessments_in_lesson):
            if assessment.id == current_assessment.id:
                current_index = i
                break

        if current_index is None:
            return {"previous": None, "next": None}

        prev_id = assessments_in_lesson[current_index - 1].id if current_index > 0 else None
        next_id = assessments_in_lesson[current_index + 1].id if current_index < len(assessments_in_lesson) - 1 else None

        return {"previous": prev_id, "next": next_id}


# Example usage and testing
if __name__ == "__main__":
    print("Assessment Service initialized")
    # This would typically be tested through the API layer