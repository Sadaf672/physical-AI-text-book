"""
Database initialization script for the AI Robotics Course Platform.

This script sets up the initial database schema and can populate it with
essential data needed for the application to function properly.
"""

import os
import sys
from sqlalchemy import text
from backend.src.database.connection import engine, Base
from backend.src.models.course import Course, CourseDifficulty, CourseStatus
from backend.src.models.module import Module
from backend.src.models.lesson import Lesson, LessonType
from backend.src.models.student import Student, StudentStatus
from backend.src.models.instructor import Instructor
from backend.src.models.enrollment import Enrollment, EnrollmentStatus
from backend.src.models.progress import Progress, ProgressType, ProgressStatus
from backend.src.models.activity import Activity, ActivityType
from backend.src.models.assessment import Assessment, AssessmentType
from backend.src.models.grade import Grade
from backend.src.models.submission import Submission, SubmissionType, SubmissionStatus
from backend.src.models.robotics_project import RoboticsProject, ProjectType, ProjectStatus
from backend.src.models.ai_brain import AIBrain, AIModelType, AIFramework
from backend.src.models.simulation_config import SimulationConfig, EnvironmentType
from backend.src.models.hardware_profile import HardwareProfile, RobotType, ConnectionType
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_tables():
    """Create all database tables based on the defined models."""
    logger.info("Creating database tables...")
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully.")
    except Exception as e:
        logger.error(f"Error creating database tables: {e}")
        raise


def create_indexes():
    """Create database indexes as specified in the data model."""
    logger.info("Creating database indexes...")

    # Define indexes based on the data model specification
    indexes = [
        # Performance indexes
        "CREATE INDEX IF NOT EXISTS idx_courses_status ON courses (status);",
        "CREATE INDEX IF NOT EXISTS idx_students_email ON students (email);",
        "CREATE INDEX IF NOT EXISTS idx_enrollments_student_course ON enrollments (student_id, course_id);",
        "CREATE INDEX IF NOT EXISTS idx_progress_enrollment_type ON progress (enrollment_id, progress_type);",
        "CREATE INDEX IF NOT EXISTS idx_grades_assessment_student ON grades (assessment_id, student_id);",
        "CREATE INDEX IF NOT EXISTS idx_submissions_activity_student ON submissions (activity_id, student_id);",

        # Query optimization indexes
        "CREATE INDEX IF NOT EXISTS idx_progress_last_access ON progress (last_access);",
        "CREATE INDEX IF NOT EXISTS idx_submissions_submitted_at ON submissions (submitted_at);",
        "CREATE INDEX IF NOT EXISTS idx_courses_created_at ON courses (created_at);"
    ]

    try:
        with engine.connect() as conn:
            for idx_sql in indexes:
                conn.execute(text(idx_sql))
            conn.commit()
        logger.info("Database indexes created successfully.")
    except Exception as e:
        logger.error(f"Error creating database indexes: {e}")
        raise


def populate_sample_data():
    """Populate the database with sample data for initial use."""
    logger.info("Populating database with sample data...")

    try:
        from sqlalchemy.orm import sessionmaker

        Session = sessionmaker(bind=engine)
        session = Session()

        # Create a sample instructor
        from backend.src.models.instructor import Instructor
        sample_instructor = Instructor(
            email="instructor@example.com",
            first_name="Course",
            last_name="Instructor",
            employee_id="INST001",
            department="Robotics Education"
        )
        session.add(sample_instructor)
        session.flush()  # Get the ID without committing

        # Create a sample course
        sample_course = Course(
            title="Introduction to AI Robotics",
            description="A comprehensive course covering the fundamentals of AI-powered robotics",
            duration=40,
            difficulty_level=CourseDifficulty.INTERMEDIATE,
            status=CourseStatus.PUBLISHED
        )
        session.add(sample_course)
        session.flush()

        # Create modules for the course
        module1 = Module(
            course_id=sample_course.id,
            title="ROS 2 Nervous System",
            description="Understanding ROS 2 fundamentals and node communication",
            order=1,
            duration=10
        )
        session.add(module1)
        session.flush()

        module2 = Module(
            course_id=sample_course.id,
            title="Digital Twin & Simulation",
            description="Creating and working with digital twins in simulation environments",
            order=2,
            duration=10
        )
        session.add(module2)
        session.flush()

        # Create a sample lesson
        sample_lesson = Lesson(
            module_id=module1.id,
            title="ROS 2 Nodes and Topics",
            content="# ROS 2 Nodes and Topics\n\nThis lesson covers the fundamentals of ROS 2...",
            lesson_type=LessonType.THEORY,
            duration=60
        )
        session.add(sample_lesson)
        session.flush()

        # Create a sample activity
        sample_activity = Activity(
            lesson_id=sample_lesson.id,
            title="Create a Simple ROS 2 Publisher",
            description="Implement a ROS 2 node that publishes messages to a topic",
            activity_type=ActivityType.CODE_EXERCISE,
            instructions="Create a ROS 2 publisher node that publishes messages to a topic..."
        )
        session.add(sample_activity)
        session.flush()

        # Create a sample assessment
        sample_assessment = Assessment(
            lesson_id=sample_lesson.id,
            title="ROS 2 Concepts Quiz",
            assessment_type=AssessmentType.QUIZ,
            questions='[{"question": "What is a ROS 2 node?", "answer": "A process that performs computation"}]',
            passing_score=70
        )
        session.add(sample_assessment)
        session.flush()

        # Create a sample student
        sample_student = Student(
            email="student@example.com",
            first_name="Sample",
            last_name="Student",
            student_id="STU001"
        )
        session.add(sample_student)
        session.flush()

        # Create an enrollment
        sample_enrollment = Enrollment(
            student_id=sample_student.id,
            course_id=sample_course.id,
            status=EnrollmentStatus.ENROLLED
        )
        session.add(sample_enrollment)
        session.flush()

        # Create sample AI brain
        sample_ai_brain = AIBrain(
            name="Basic Movement Controller",
            model_type=AIModelType.CUSTOM,
            framework=AIFramework.PYTORCH,
            model_path="/models/basic_movement.pt",
            input_format="sensor_data",
            output_format="motor_commands"
        )
        session.add(sample_ai_brain)
        session.flush()

        # Create sample simulation config
        sample_sim_config = SimulationConfig(
            module_id=module1.id,
            name="Basic Navigation Environment",
            environment_type=EnvironmentType.GAZEBO,
            config_file_path="/simulation/config/basic_nav.yaml",
            robot_model="unitree_go1"
        )
        session.add(sample_sim_config)
        session.flush()

        # Create sample hardware profile
        sample_hw_profile = HardwareProfile(
            name="Unitree Go1 Default",
            robot_type=RobotType.UNITREE_GO1,
            connection_type=ConnectionType.ROS2,
            parameters='{"ip": "192.168.123.10", "port": 8880}'
        )
        session.add(sample_hw_profile)

        session.commit()
        logger.info("Sample data populated successfully.")

    except Exception as e:
        logger.error(f"Error populating sample data: {e}")
        session.rollback()
        raise
    finally:
        session.close()


def init_database(reset=False):
    """
    Initialize the database with tables, indexes, and sample data.

    Args:
        reset (bool): If True, drop existing tables before recreating them
    """
    if reset:
        logger.info("Resetting database (dropping existing tables)...")
        try:
            Base.metadata.drop_all(bind=engine)
            logger.info("Existing tables dropped.")
        except Exception as e:
            logger.error(f"Error dropping tables: {e}")
            raise

    create_tables()
    create_indexes()
    populate_sample_data()


if __name__ == "__main__":
    # Check command line arguments
    reset_db = "--reset" in sys.argv or "-r" in sys.argv

    logger.info("Starting database initialization...")
    init_database(reset=reset_db)
    logger.info("Database initialization completed successfully.")