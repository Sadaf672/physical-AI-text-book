"""
Authentication middleware for the AI Robotics Course Platform.

This module provides authentication and authorization functionality
using JWT tokens for securing API endpoints.
"""

from fastapi import Request, HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional, Dict, Any
import jwt
import os
from datetime import datetime, timedelta
from passlib.context import CryptContext
from backend.src.api.helpers import handle_unauthorized
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

# HTTP Bearer token scheme for dependency injection
security = HTTPBearer()


class TokenData(BaseModel):
    """Data model for token payload."""
    user_id: str
    user_type: str  # student, instructor, admin
    exp: Optional[int] = None


class AuthMiddleware:
    """Authentication middleware class with utility methods."""

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a plain password against a hashed password."""
        return pwd_context.verify(plain_password, hashed_password)

    @staticmethod
    def get_password_hash(password: str) -> str:
        """Generate a hash for a plain password."""
        return pwd_context.hash(password)

    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """Create a JWT access token."""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

        to_encode.update({"exp": expire.timestamp()})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt

    @staticmethod
    def create_refresh_token(data: dict) -> str:
        """Create a JWT refresh token."""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
        to_encode.update({"exp": expire.timestamp()})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt

    @staticmethod
    def decode_token(token: str) -> Optional[TokenData]:
        """Decode a JWT token and return the token data."""
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            user_id: str = payload.get("user_id")
            user_type: str = payload.get("user_type")

            if user_id is None or user_type is None:
                return None

            token_data = TokenData(
                user_id=user_id,
                user_type=user_type,
                exp=payload.get("exp")
            )

            # Check if token is expired
            if token_data.exp and datetime.utcnow().timestamp() > token_data.exp:
                return None

            return token_data
        except jwt.JWTError:
            logger.warning("Invalid JWT token")
            return None
        except Exception as e:
            logger.error(f"Error decoding token: {e}")
            return None

    @staticmethod
    async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> TokenData:
        """Dependency to get the current user from the token."""
        token = credentials.credentials
        token_data = AuthMiddleware.decode_token(token)

        if token_data is None:
            raise handle_unauthorized("Could not validate credentials")

        return token_data

    @staticmethod
    async def get_current_active_user(current_user: TokenData = Depends(get_current_user)) -> TokenData:
        """Dependency to get the current active user."""
        # Here you could add additional checks to ensure user is active
        # For example, check if user is not suspended or deactivated
        return current_user

    @staticmethod
    def require_user_type(required_type: str):
        """Decorator to require a specific user type."""
        async def user_type_checker(current_user: TokenData = Depends(get_current_active_user)):
            if current_user.user_type != required_type:
                raise handle_unauthorized(f"Access denied: {required_type} role required")
            return current_user
        return user_type_checker

    @staticmethod
    def require_any_of_user_types(allowed_types: list):
        """Decorator to require any of the specified user types."""
        async def user_type_checker(current_user: TokenData = Depends(get_current_active_user)):
            if current_user.user_type not in allowed_types:
                raise handle_unauthorized(f"Access denied: Must be one of {allowed_types}")
            return current_user
        return user_type_checker


# Convenience functions for different user types
async def get_current_student(current_user: TokenData = Depends(AuthMiddleware.get_current_active_user)) -> TokenData:
    """Dependency to get the current student user."""
    if current_user.user_type != "student":
        raise handle_unauthorized("Student access required")
    return current_user


async def get_current_instructor(current_user: TokenData = Depends(AuthMiddleware.get_current_active_user)) -> TokenData:
    """Dependency to get the current instructor user."""
    if current_user.user_type != "instructor":
        raise handle_unauthorized("Instructor access required")
    return current_user


async def get_current_admin(current_user: TokenData = Depends(AuthMiddleware.get_current_active_user)) -> TokenData:
    """Dependency to get the current admin user."""
    if current_user.user_type != "admin":
        raise handle_unauthorized("Admin access required")
    return current_user


# Middleware function for FastAPI
async def auth_middleware(request: Request, call_next):
    """Middleware to add authentication information to request."""
    # Extract token if present
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.startswith("Bearer "):
        token = auth_header[7:]  # Remove "Bearer " prefix
        token_data = AuthMiddleware.decode_token(token)
        if token_data:
            request.state.current_user = token_data
        else:
            request.state.current_user = None
    else:
        request.state.current_user = None

    response = await call_next(request)
    return response


# Example usage functions
def create_user_token(user_id: str, user_type: str) -> Dict[str, str]:
    """Create both access and refresh tokens for a user."""
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = AuthMiddleware.create_access_token(
        data={"user_id": user_id, "user_type": user_type},
        expires_delta=access_token_expires
    )
    refresh_token = AuthMiddleware.create_refresh_token(
        data={"user_id": user_id, "user_type": user_type}
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


def verify_user_token(token: str) -> Optional[TokenData]:
    """Verify a user token and return user information."""
    return AuthMiddleware.decode_token(token)


# Example token payload structure
EXAMPLE_TOKEN_PAYLOAD = {
    "user_id": "user-uuid-here",
    "user_type": "student",  # student, instructor, admin
    "exp": 1234567890  # Unix timestamp for expiration
}


if __name__ == "__main__":
    # Example usage
    print("Authentication middleware initialized")

    # Example of creating a token
    example_token = AuthMiddleware.create_access_token(
        data={"user_id": "test-user", "user_type": "student"}
    )
    print(f"Example token: {example_token}")

    # Example of decoding a token
    decoded = AuthMiddleware.decode_token(example_token)
    print(f"Decoded token: {decoded}")