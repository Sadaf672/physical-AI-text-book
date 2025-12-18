"""
RoboticsProject service for the AI Robotics Course Platform.

This module provides business logic for managing student robotics projects, including
creation, retrieval, updating, and deletion of robotics project entities.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import and_, or_, func
from backend.src.models.robotics_project import RoboticsProject, ProjectType, ProjectStatus
from backend.src.models.student import Student
from backend.src.models.course import Course
from backend.src.models.module import Module
from backend.src.models.lesson import Lesson
from backend.src.models.activity import Activity
from backend.src.api.helpers import handle_validation_error, handle_not_found
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RoboticsProjectService:
    """Service class for handling robotics project-related business logic."""

    @staticmethod
    def create_robotics_project(
        db: Session,
        student_id: str,
        title: str,
        description: str,
        project_type: str,
        config: Optional[str] = None
    ) -> RoboticsProject:
        """
        Create a new robotics project.

        Args:
            db: Database session
            student_id: ID of the student creating the project
            title: Project title
            description: Project description
            project_type: Type of project (simulation, hardware, hybrid)
            config: JSON string with project configuration (optional)

        Returns:
            Created RoboticsProject object
        """
        # Validate inputs
        if not RoboticsProject.validate_title(title):
            raise handle_validation_error(f"Invalid project title: {title}. Title must be 1-200 characters.")

        if not RoboticsProject.validate_description(description):
            raise handle_validation_error("Project description is required.")

        if config and not RoboticsProject.validate_config(config):
            raise handle_validation_error("Invalid project configuration JSON format.")

        # Validate project type
        try:
            project_type_enum = ProjectType(project_type.lower())
        except ValueError:
            raise handle_validation_error(f"Invalid project type: {project_type}. Must be one of {[e.value for e in ProjectType]}")

        # Verify student exists
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise handle_not_found("student", student_id)

        # Create robotics project object
        project = RoboticsProject(
            student_id=student_id,
            title=title,
            description=description,
            project_type=project_type_enum,
            config=config
        )

        try:
            db.add(project)
            db.commit()
            db.refresh(project)
            logger.info(f"Robotics project created successfully: {project.id}")
            return project
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error creating robotics project: {e}")
            raise handle_validation_error("Robotics project creation failed due to a database constraint violation.")

    @staticmethod
    def get_robotics_project_by_id(db: Session, project_id: str) -> Optional[RoboticsProject]:
        """
        Retrieve a robotics project by its ID.

        Args:
            db: Database session
            project_id: ID of the project to retrieve

        Returns:
            RoboticsProject object if found, None otherwise
        """
        project = db.query(RoboticsProject).filter(RoboticsProject.id == project_id).first()
        if not project:
            logger.warning(f"Robotics project not found: {project_id}")
            return None
        return project

    @staticmethod
    def get_robotics_project_by_id_or_404(db: Session, project_id: str, request_id: Optional[str] = None) -> RoboticsProject:
        """
        Retrieve a robotics project by its ID or raise a 404 error.

        Args:
            db: Database session
            project_id: ID of the project to retrieve
            request_id: Optional request identifier

        Returns:
            RoboticsProject object if found

        Raises:
            HTTPException with 404 status if project not found
        """
        project = RoboticsProjectService.get_robotics_project_by_id(db, project_id)
        if not project:
            raise handle_not_found("robotics_project", project_id, request_id)
        return project

    @staticmethod
    def get_robotics_projects_by_student(db: Session, student_id: str, skip: int = 0, limit: int = 100) -> List[RoboticsProject]:
        """
        Retrieve all robotics projects for a specific student.

        Args:
            db: Database session
            student_id: ID of the student
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of RoboticsProject objects
        """
        projects = (
            db.query(RoboticsProject)
            .filter(RoboticsProject.student_id == student_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
        return projects

    @staticmethod
    def get_robotics_projects_by_type(db: Session, project_type: str, skip: int = 0, limit: int = 100) -> List[RoboticsProject]:
        """
        Retrieve all robotics projects of a specific type.

        Args:
            db: Database session
            project_type: Type of project to filter by
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of RoboticsProject objects
        """
        try:
            project_type_enum = ProjectType(project_type.lower())
            projects = (
                db.query(RoboticsProject)
                .filter(RoboticsProject.project_type == project_type_enum)
                .offset(skip)
                .limit(limit)
                .all()
            )
            return projects
        except ValueError:
            raise handle_validation_error(f"Invalid project type: {project_type}. Must be one of {[e.value for e in ProjectType]}")

    @staticmethod
    def get_robotics_projects_by_status(db: Session, status: str, skip: int = 0, limit: int = 100) -> List[RoboticsProject]:
        """
        Retrieve all robotics projects with a specific status.

        Args:
            db: Database session
            status: Status to filter by
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of RoboticsProject objects
        """
        try:
            status_enum = ProjectStatus(status.lower())
            projects = (
                db.query(RoboticsProject)
                .filter(RoboticsProject.status == status_enum)
                .offset(skip)
                .limit(limit)
                .all()
            )
            return projects
        except ValueError:
            raise handle_validation_error(f"Invalid status: {status}. Must be one of {[e.value for e in ProjectStatus]}")

    @staticmethod
    def update_robotics_project(
        db: Session,
        project_id: str,
        title: Optional[str] = None,
        description: Optional[str] = None,
        project_type: Optional[str] = None,
        config: Optional[str] = None,
        status: Optional[str] = None
    ) -> Optional[RoboticsProject]:
        """
        Update an existing robotics project.

        Args:
            db: Database session
            project_id: ID of the project to update
            title: New project title (optional)
            description: New project description (optional)
            project_type: New project type (optional)
            config: New project configuration (optional)
            status: New project status (optional)

        Returns:
            Updated RoboticsProject object if successful, None if project not found
        """
        project = RoboticsProjectService.get_robotics_project_by_id(db, project_id)
        if not project:
            return None

        # Update fields if provided
        if title is not None:
            if not RoboticsProject.validate_title(title):
                raise handle_validation_error(f"Invalid project title: {title}. Title must be 1-200 characters.")
            project.title = title

        if description is not None:
            if not RoboticsProject.validate_description(description):
                raise handle_validation_error("Project description is required.")
            project.description = description

        if project_type is not None:
            try:
                project_type_enum = ProjectType(project_type.lower())
                project.project_type = project_type_enum
            except ValueError:
                raise handle_validation_error(f"Invalid project type: {project_type}. Must be one of {[e.value for e in ProjectType]}")

        if config is not None:
            if config and not RoboticsProject.validate_config(config):
                raise handle_validation_error("Invalid project configuration JSON format.")
            project.config = config

        if status is not None:
            try:
                status_enum = ProjectStatus(status.lower())
                project.status = status_enum
            except ValueError:
                raise handle_validation_error(f"Invalid status: {status}. Must be one of {[e.value for e in ProjectStatus]}")

        # Update the timestamp
        project.updated_at = func.now()

        try:
            db.commit()
            db.refresh(project)
            logger.info(f"Robotics project updated successfully: {project.id}")
            return project
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error updating robotics project: {e}")
            raise handle_validation_error("Robotics project update failed due to a database constraint violation.")

    @staticmethod
    def delete_robotics_project(db: Session, project_id: str) -> bool:
        """
        Delete a robotics project by its ID.

        Args:
            db: Database session
            project_id: ID of the project to delete

        Returns:
            True if project was deleted, False if project was not found
        """
        project = RoboticsProjectService.get_robotics_project_by_id(db, project_id)
        if not project:
            return False

        try:
            db.delete(project)
            db.commit()
            logger.info(f"Robotics project deleted successfully: {project_id}")
            return True
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error deleting robotics project: {e}")
            raise handle_validation_error("Robotics project deletion failed due to existing dependencies.")

    @staticmethod
    def update_project_status(db: Session, project_id: str, new_status: str) -> Optional[RoboticsProject]:
        """
        Update the status of a robotics project.

        Args:
            db: Database session
            project_id: ID of the project to update
            new_status: New status for the project

        Returns:
            Updated RoboticsProject object if successful, None if project not found
        """
        project = RoboticsProjectService.get_robotics_project_by_id(db, project_id)
        if not project:
            return None

        try:
            status_enum = ProjectStatus(new_status.lower())
            project.status = status_enum
            project.updated_at = func.now()

            db.commit()
            db.refresh(project)
            logger.info(f"Robotics project status updated: {project.id} -> {new_status}")
            return project
        except ValueError:
            raise handle_validation_error(f"Invalid status: {new_status}. Must be one of {[e.value for e in ProjectStatus]}")
        except IntegrityError as e:
            db.rollback()
            logger.error(f"Error updating project status: {e}")
            raise handle_validation_error("Project status update failed.")

    @staticmethod
    def get_robotics_project_statistics(db: Session, project_id: str) -> Dict[str, Any]:
        """
        Get comprehensive statistics for a robotics project.

        Args:
            db: Database session
            project_id: ID of the project

        Returns:
            Dictionary with project statistics
        """
        project = RoboticsProjectService.get_robotics_project_by_id_or_404(db, project_id)

        # Get related student information
        student = db.query(Student).filter(Student.id == project.student_id).first()

        stats = {
            "project_id": project.id,
            "student_id": project.student_id,
            "title": project.title,
            "description": project.description,
            "project_type": project.project_type.value,
            "status": project.status.value,
            "config_available": project.config is not None,
            "created_at": project.created_at.isoformat() if project.created_at else None,
            "updated_at": project.updated_at.isoformat() if project.updated_at else None,
            "student": {
                "id": student.id,
                "email": student.email,
                "first_name": student.first_name,
                "last_name": student.last_name
            } if student else None
        }

        return stats

    @staticmethod
    def search_robotics_projects(db: Session, search_term: str, skip: int = 0, limit: int = 100) -> List[RoboticsProject]:
        """
        Search for robotics projects by title or description.

        Args:
            db: Database session
            search_term: Term to search for
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of RoboticsProject objects matching the search term
        """
        projects = (
            db.query(RoboticsProject)
            .filter(
                or_(
                    RoboticsProject.title.ilike(f"%{search_term}%"),
                    RoboticsProject.description.ilike(f"%{search_term}%")
                )
            )
            .offset(skip)
            .limit(limit)
            .all()
        )
        return projects

    @staticmethod
    def get_student_project_summary(db: Session, student_id: str) -> Dict[str, Any]:
        """
        Get a summary of all robotics projects for a student.

        Args:
            db: Database session
            student_id: ID of the student

        Returns:
            Dictionary with project summary information
        """
        projects = RoboticsProjectService.get_robotics_projects_by_student(db, student_id)

        if not projects:
            return {
                "student_id": student_id,
                "total_projects": 0,
                "projects_by_type": {},
                "projects_by_status": {}
            }

        # Count projects by type
        projects_by_type = {}
        for proj_type in ProjectType:
            count = sum(1 for p in projects if p.project_type == proj_type)
            if count > 0:
                projects_by_type[proj_type.value] = count

        # Count projects by status
        projects_by_status = {}
        for status in ProjectStatus:
            count = sum(1 for p in projects if p.status == status)
            if count > 0:
                projects_by_status[status.value] = count

        summary = {
            "student_id": student_id,
            "total_projects": len(projects),
            "projects_by_type": projects_by_type,
            "projects_by_status": projects_by_status,
            "latest_project": projects[0].to_dict() if projects else None
        }

        return summary

    @staticmethod
    def get_projects_by_student_and_type(db: Session, student_id: str, project_type: str) -> List[RoboticsProject]:
        """
        Get all robotics projects for a student of a specific type.

        Args:
            db: Database session
            student_id: ID of the student
            project_type: Type of project to filter by

        Returns:
            List of RoboticsProject objects
        """
        try:
            project_type_enum = ProjectType(project_type.lower())
            projects = (
                db.query(RoboticsProject)
                .filter(and_(RoboticsProject.student_id == student_id, RoboticsProject.project_type == project_type_enum))
                .all()
            )
            return projects
        except ValueError:
            raise handle_validation_error(f"Invalid project type: {project_type}. Must be one of {[e.value for e in ProjectType]}")

    @staticmethod
    def get_project_with_relationships(db: Session, project_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a robotics project with its related data (student).

        Args:
            db: Database session
            project_id: ID of the project

        Returns:
            Dictionary with project data and related information
        """
        project = RoboticsProjectService.get_robotics_project_by_id(db, project_id)
        if not project:
            return None

        student = db.query(Student).filter(Student.id == project.student_id).first()

        return {
            "project": project.to_dict(),
            "student": {
                "id": student.id,
                "email": student.email,
                "first_name": student.first_name,
                "last_name": student.last_name
            } if student else None
        }

    @staticmethod
    def get_projects_by_status_and_type(db: Session, status: str, project_type: str, skip: int = 0, limit: int = 100) -> List[RoboticsProject]:
        """
        Get robotics projects filtered by both status and type.

        Args:
            db: Database session
            status: Status to filter by
            project_type: Type to filter by
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of RoboticsProject objects
        """
        try:
            status_enum = ProjectStatus(status.lower())
            project_type_enum = ProjectType(project_type.lower())

            projects = (
                db.query(RoboticsProject)
                .filter(and_(
                    RoboticsProject.status == status_enum,
                    RoboticsProject.project_type == project_type_enum
                ))
                .offset(skip)
                .limit(limit)
                .all()
            )
            return projects
        except ValueError as e:
            raise handle_validation_error(f"Invalid status or project type: {str(e)}")


# Example usage and testing
if __name__ == "__main__":
    print("RoboticsProject Service initialized")
    # This would typically be tested through the API layer