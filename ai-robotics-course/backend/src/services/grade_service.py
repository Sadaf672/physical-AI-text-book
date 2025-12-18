"""
Grade service for the AI Robotics Course Platform.

This module provides business logic for managing student grades, including
creation, retrieval, updating, and deletion of grade entities.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import and_, or_, func
from backend.src.models.grade import Grade
from backend.src.models.assessment import Assessment
from backend.src.models.student import Student
from backend.src.models.instructor import Instructor
from backend.src.models.course import Course
from backend.src.models.module import Module
from backend.src.models.lesson import Lesson
from backend.src.api.helpers import handle_validation_error, handle_not_found
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class GradeService:
    """Service class for handling grade-related business logic."""

    @staticmethod
    def create_grade(
        db: Session,
        assessment_id: str,
        student_id: str,
        score: float,
        max_score: float = 100.0,
        feedback: Optional[str] = None,
        grader_id: Optional[str] = None
    ) -> Grade:
        """
        Create a new grade.

        Args:
            db: Database session
            assessment_id: ID of the assessment
            student_id: ID of the student
            score: Score achieved (0.0 to max_score)
            max_score: Maximum possible score (default: 100.0)
            feedback: Instructor feedback (optional)
            grader_id: ID of the grader/instructor (optional)

        Returns:
            Created Grade object
        """
        # Validate inputs
        if not Grade.validate_score(score):
            raise handle_validation_error(f"Invalid score: {score}. Score must be between 0.0 and {max_score}.")

        if not Grade.validate_max_score(max_score):
            raise handle_validation_error(f"Invalid max score: {max_score}. Max score must be positive.")

        if score > max_score:
            raise handle_validation_error(f"Score ({score}) cannot be greater than max score ({max_score}).")

        # Verify assessment exists
        assessment = db.query(Assessment).filter(Assessment.id == assessment_id).first()
        if not assessment:
            raise handle_not_found("assessment", assessment_id)

        # Verify student exists
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise handle_not_found("student", student_id)

        # Verify grader exists if provided
        if grader_id:
            grader = db.query(Instructor).filter(Instructor.id == grader_id).first()
            if not grader:
                raise handle_not_found("instructor", grader_id)

        # Check if grade already exists for this student and assessment
        existing_grade = (
            db.query(Grade)
            .filter(and_(Grade.assessment_id == assessment_id, Grade.student_id == student_id))
            .first()
        )
        if existing_grade:
            # Update existing grade instead of creating a new one
            existing_grade.score = score
            existing_grade.max_score = max_score
            existing_grade.feedback = feedback
            existing_grade.grader_id = grader_id
            existing_grade.graded_at = func.now()
            existing_grade.updated_at = func.now()

            try:
                db.commit()
                db.refresh(existing_grade)
                logger.info(f"Grade updated successfully: {existing_grade.id}")
                return existing_grade
            except IntegrityError as e:
                db.rollback()
                logger.error(f"Error updating grade: {e}")
                raise handle_validation_error("Grade update failed due to a database constraint violation.")
        else:
            # Create new grade object
            grade = Grade(
                assessment_id=assessment_id,
                student_id=student_id,
                score=score,
                max_score=max_score,
                feedback=feedback,
                grader_id=grader_id
            )

            try:
                db.add(grade)
                db.commit()
                db.refresh(grade)
                logger.info(f"Grade created successfully: {grade.id}")
                return grade
            except IntegrityError as e:
                db.rollback()
                logger.error(f"Error creating grade: {e}")
                raise handle_validation_error("Grade creation failed due to a database constraint violation.")

    @staticmethod
    def get_grade_by_id(db: Session, grade_id: str) -> Optional[Grade]:
        """
        Retrieve a grade by its ID.

        Args:
            db: Database session
            grade_id: ID of the grade to retrieve

        Returns:
            Grade object if found, None otherwise
        """
        grade = db.query(Grade).filter(Grade.id == grade_id).first()
        if not grade:
            logger.warning(f"Grade not found: {grade_id}")
            return None
        return grade

    @staticmethod
    def get_grade_by_id_or_404(db: Session, grade_id: str, request_id: Optional[str] = None) -> Grade:
        """
        Retrieve a grade by its ID or raise a 404 error.

        Args:
            db: Database session
            grade_id: ID of the grade to retrieve
            request_id: Optional request identifier

        Returns:
            Grade object if found

        Raises:
            HTTPException with 404 status if grade not found
        """
        grade = GradeService.get_grade_by_id(db, grade_id)
        if not grade:
            raise handle_not_found("grade", grade_id, request_id)
        return grade

    @staticmethod
    def get_grade_by_student_and_assessment(db: Session, student_id: str, assessment_id: str) -> Optional[Grade]:
        """
        Retrieve a grade by student and assessment IDs.

        Args:
            db: Database session
            student_id: ID of the student
            assessment_id: ID of the assessment

        Returns:
            Grade object if found, None otherwise
        """
        grade = (
            db.query(Grade)
            .filter(and_(Grade.student_id == student_id, Grade.assessment_id == assessment_id))
            .first()
        )
        if not grade:
            logger.warning(f"Grade not found for student {student_id} and assessment {assessment_id}")
            return None
        return grade

    @staticmethod
    def get_grades_by_student(db: Session, student_id: str, skip: int = 0, limit: int = 100) -> List[Grade]:
        """
        Retrieve all grades for a specific student.

        Args:
            db: Database session
            student_id: ID of the student
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Grade objects
        """
        grades = (
            db.query(Grade)
            .filter(Grade.student_id == student_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
        return grades

    @staticmethod
    def get_grades_by_assessment(db: Session, assessment_id: str, skip: int = 0, limit: int = 100) -> List[Grade]:
        """
        Retrieve all grades for a specific assessment.

        Args:
            db: Database session
            assessment_id: ID of the assessment
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Grade objects
        """
        grades = (
            db.query(Grade)
            .filter(Grade.assessment_id == assessment_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
        return grades

    @staticmethod
    def get_grades_by_instructor(db: Session, grader_id: str, skip: int = 0, limit: int = 100) -> List[Grade]:
        """
        Retrieve all grades given by a specific instructor.

        Args:
            db: Database session
            grader_id: ID of the grader/instructor
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of Grade objects
        """
        grades = (
            db.query(Grade)
            .filter(Grade.grader_id == grader_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
        return grades

    @staticmethod
    def update_grade(
        db: Session,
        grade_id: str,
        score: Optional[float] = None,
        max_score: Optional[float] = None,
        feedback: Optional[str] = None,
        grader_id: Optional[str] = None
    ) -> Optional[Grade]:
        """
        Update an existing grade.

        Args:
            db: Database session
            grade_id: ID of the grade to update
            score: New score (optional)
            max_score: New max score (optional)
            feedback: New feedback (optional)
            grader_id: New grader ID (optional)

        Returns:
            Updated Grade object if successful, None if grade not found
        """
        grade = GradeService.get_grade_by_id(db, grade_id)
        if not grade:
            return None

        # Update fields if provided
        if score is not None:
            if not Grade.validate_score(score):
                raise handle_validation_error(f"Invalid score: {score}. Score must be between 0.0 and {grade.max_score if max_score is None else max_score}.")
            if max_score is None and score > grade.max_score:
                raise handle_validation_error(f"Score ({score}) cannot be greater than current max score ({grade.max_score}).")
            elif max_score and score > max_score:
                raise handle_validation_error(f"Score ({score}) cannot be greater than new max score ({max_score}).")
            grade.score = score

        if max_score is not None:
            if not Grade.validate_max_score(max_score):
                raise handle_validation_error(f"Invalid max score: {max_score}. Max score must be positive.")
            if score is not None and score > max_score:
                raise handle_validation_error(f"Current score ({score}) cannot be greater than new max score ({max_score}).")
            elif score is None and grade.score > max_score:
                raise handle_validation_error(f"Existing score ({grade.score}) cannot be greater than new max score ({max_score}).")
            grade.max_score = max_score

        if feedback is not None:
            grade.feedback = feedback

        if grader_id is not None:
            # Verify grader exists
            grader = db.query(Instructor).filter(Instructor.id == grader_id).first()
            if not grader:
                raise handle_not_found("instructor", grader_id)
            grade.grader_id = grader_id

        # Update the timestamp
        grade.updated_at = func.now()

        try:
            db.commit()
            db.refresh(grade)
            logger.info(f"Grade updated successfully: {grade.id}")
            return grade
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error updating grade: {e}")
            raise handle_validation_error("Grade update failed due to a database constraint violation.")

    @staticmethod
    def delete_grade(db: Session, grade_id: str) -> bool:
        """
        Delete a grade by its ID.

        Args:
            db: Database session
            grade_id: ID of the grade to delete

        Returns:
            True if grade was deleted, False if grade was not found
        """
        grade = GradeService.get_grade_by_id(db, grade_id)
        if not grade:
            return False

        try:
            db.delete(grade)
            db.commit()
            logger.info(f"Grade deleted successfully: {grade_id}")
            return True
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error deleting grade: {e}")
            raise handle_validation_error("Grade deletion failed due to existing dependencies.")

    @staticmethod
    def get_grade_percentage(grade: Grade) -> float:
        """
        Calculate the percentage score for a grade.

        Args:
            grade: Grade object

        Returns:
            Percentage score as a float
        """
        return grade.percentage

    @staticmethod
    def is_grade_passing(grade: Grade, passing_score: Optional[float] = None) -> bool:
        """
        Check if a grade is passing.

        Args:
            grade: Grade object
            passing_score: Minimum percentage to pass (optional, defaults to assessment's passing score)

        Returns:
            True if grade is passing, False otherwise
        """
        if passing_score is not None:
            return grade.percentage >= passing_score
        else:
            # In a real system, you might want to fetch the assessment's passing score
            # For now, we'll use the default of 70%
            return grade.percentage >= 70.0

    @staticmethod
    def get_student_course_grade(db: Session, student_id: str, course_id: str) -> Optional[Dict[str, Any]]:
        """
        Calculate the overall grade for a student in a course.

        Args:
            db: Database session
            student_id: ID of the student
            course_id: ID of the course

        Returns:
            Dictionary with course grade information, or None if no grades exist
        """
        # Get all assessments in the course
        assessments = (
            db.query(Assessment)
            .join(Lesson)
            .join(Module)
            .filter(Module.course_id == course_id)
            .all()
        )

        if not assessments:
            return None

        # Get grades for this student for assessments in this course
        grades = []
        for assessment in assessments:
            grade = GradeService.get_grade_by_student_and_assessment(db, student_id, assessment.id)
            if grade:
                grades.append(grade)

        if not grades:
            return None

        # Calculate overall course grade
        # For simplicity, we'll calculate as average of all assessment percentages
        total_percentage = sum([g.percentage for g in grades])
        avg_percentage = total_percentage / len(grades)

        # Determine letter grade based on percentage
        if avg_percentage >= 90:
            letter_grade = "A"
        elif avg_percentage >= 80:
            letter_grade = "B"
        elif avg_percentage >= 70:
            letter_grade = "C"
        elif avg_percentage >= 60:
            letter_grade = "D"
        else:
            letter_grade = "F"

        return {
            "student_id": student_id,
            "course_id": course_id,
            "average_percentage": round(avg_percentage, 2),
            "letter_grade": letter_grade,
            "assessment_count": len(grades),
            "completed_assessments": len(grades)
        }

    @staticmethod
    def get_grade_statistics(db: Session, grade_id: str) -> Dict[str, Any]:
        """
        Get comprehensive statistics for a grade.

        Args:
            db: Database session
            grade_id: ID of the grade

        Returns:
            Dictionary with grade statistics
        """
        grade = GradeService.get_grade_by_id_or_404(db, grade_id)

        # Get the assessment for this grade to get the passing score
        assessment = db.query(Assessment).filter(Assessment.id == grade.assessment_id).first()

        stats = {
            "grade_id": grade.id,
            "student_id": grade.student_id,
            "assessment_id": grade.assessment_id,
            "score": grade.score,
            "max_score": grade.max_score,
            "percentage": grade.percentage,
            "feedback": grade.feedback,
            "graded_at": grade.graded_at.isoformat() if grade.graded_at else None,
            "grader_id": grade.grader_id,
            "created_at": grade.created_at.isoformat() if grade.created_at else None,
            "updated_at": grade.updated_at.isoformat() if grade.updated_at else None,
            "is_passing": grade.is_passing(assessment.passing_score if assessment else 70.0),
            "passing_score": assessment.passing_score if assessment else 70.0
        }

        # Add assessment information
        if assessment:
            stats["assessment"] = {
                "id": assessment.id,
                "title": assessment.title,
                "type": assessment.assessment_type.value,
                "passing_score": assessment.passing_score
            }

        # Add student information
        student = db.query(Student).filter(Student.id == grade.student_id).first()
        if student:
            stats["student"] = {
                "id": student.id,
                "email": student.email,
                "first_name": student.first_name,
                "last_name": student.last_name
            }

        # Add grader information if available
        if grade.grader_id:
            grader = db.query(Instructor).filter(Instructor.id == grade.grader_id).first()
            if grader:
                stats["grader"] = {
                    "id": grader.id,
                    "email": grader.email,
                    "first_name": grader.first_name,
                    "last_name": grader.last_name
                }

        return stats

    @staticmethod
    def get_student_grade_history(db: Session, student_id: str, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get a student's grade history with assessment and course information.

        Args:
            db: Database session
            student_id: ID of the student
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of dictionaries with grade history information
        """
        # Get grades with related information
        grade_data = (
            db.query(Grade, Assessment, Lesson, Module, Course)
            .join(Assessment)
            .join(Lesson, Assessment.lesson_id == Lesson.id)
            .join(Module, Lesson.module_id == Module.id)
            .join(Course, Module.course_id == Course.id)
            .filter(Grade.student_id == student_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

        history = []
        for grade, assessment, lesson, module, course in grade_data:
            history.append({
                "grade": {
                    "id": grade.id,
                    "score": grade.score,
                    "max_score": grade.max_score,
                    "percentage": grade.percentage,
                    "graded_at": grade.graded_at.isoformat() if grade.graded_at else None,
                    "feedback": grade.feedback
                },
                "assessment": {
                    "id": assessment.id,
                    "title": assessment.title,
                    "type": assessment.assessment_type.value,
                    "passing_score": assessment.passing_score
                },
                "lesson": {
                    "id": lesson.id,
                    "title": lesson.title
                },
                "module": {
                    "id": module.id,
                    "title": module.title
                },
                "course": {
                    "id": course.id,
                    "title": course.title
                }
            })

        return history

    @staticmethod
    def get_class_average_for_assessment(db: Session, assessment_id: str) -> Dict[str, Any]:
        """
        Get class average statistics for an assessment.

        Args:
            db: Database session
            assessment_id: ID of the assessment

        Returns:
            Dictionary with class average statistics
        """
        grades = GradeService.get_grades_by_assessment(db, assessment_id)

        if not grades:
            return {
                "assessment_id": assessment_id,
                "student_count": 0,
                "average_score": 0.0,
                "average_percentage": 0.0,
                "highest_score": 0.0,
                "lowest_score": 0.0,
                "pass_rate": 0.0
            }

        scores = [g.score for g in grades]
        percentages = [g.percentage for g in grades]

        # Get assessment to determine passing score
        assessment = db.query(Assessment).filter(Assessment.id == assessment_id).first()
        passing_score = assessment.passing_score if assessment else 70.0

        passing_grades = [g for g in grades if g.is_passing(passing_score)]
        pass_rate = (len(passing_grades) / len(grades)) * 100 if grades else 0.0

        stats = {
            "assessment_id": assessment_id,
            "student_count": len(grades),
            "average_score": sum(scores) / len(scores),
            "average_percentage": sum(percentages) / len(percentages),
            "highest_score": max(scores),
            "lowest_score": min(scores),
            "pass_rate": round(pass_rate, 2)
        }

        return stats


# Example usage and testing
if __name__ == "__main__":
    print("Grade Service initialized")
    # This would typically be tested through the API layer