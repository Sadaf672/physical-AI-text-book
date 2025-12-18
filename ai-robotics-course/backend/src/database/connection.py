"""
Database connection module for the AI Robotics Course Platform.

This module provides the database connection setup using SQLAlchemy,
including the base class for all models and connection pooling configuration.
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, session
from sqlalchemy.pool import QueuePool
import os
from typing import Generator
from contextlib import contextmanager
import logging

# Get database URL from environment variable or use default
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://robotics:password@localhost:5432/robotics_course"
)

# Create the SQLAlchemy engine with connection pooling
engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=10,  # Number of connections to maintain in the pool
    max_overflow=20,  # Number of connections that can be created beyond pool_size
    pool_pre_ping=True,  # Verify connections before use
    pool_recycle=3600,  # Recycle connections after 1 hour
    echo=False  # Set to True to log SQL queries (useful for debugging)
)

# Create a configured "SessionLocal" class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create a Base class for declarative models
Base = declarative_base()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def get_db() -> Generator[session.Session, None, None]:
    """
    Dependency function to get a database session.

    This function is designed to be used with FastAPI dependency injection.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def get_db_context():
    """
    Context manager for database sessions.

    Use this when you need a database session outside of FastAPI dependency injection.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Initialize the database by creating all tables.

    This function should be called during application startup.
    """
    logger.info("Initializing database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully.")


def get_engine():
    """
    Get the SQLAlchemy engine instance.

    This can be useful for advanced database operations.
    """
    return engine


if __name__ == "__main__":
    # When run directly, initialize the database
    init_db()
    print("Database initialized successfully.")