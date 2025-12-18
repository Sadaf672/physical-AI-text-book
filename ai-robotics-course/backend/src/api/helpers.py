"""
API response helpers for the AI Robotics Course Platform.

This module provides utility functions for creating standardized API responses
that follow the same structure across the application.
"""

from typing import Any, Dict, Optional, Union
from fastapi import HTTPException, status
from pydantic import BaseModel
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class APIResponse(BaseModel):
    """
    Standard API response model.

    This model defines the structure for all API responses in the application.
    """
    success: bool
    data: Optional[Any] = None
    message: Optional[str] = None
    error: Optional[Dict[str, Any]] = None
    timestamp: datetime = datetime.utcnow()
    request_id: Optional[str] = None


def create_success_response(
    data: Optional[Any] = None,
    message: Optional[str] = None,
    request_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Create a standardized success response.

    Args:
        data: The response data
        message: Optional success message
        request_id: Optional request identifier

    Returns:
        Dictionary with standardized success response structure
    """
    response = APIResponse(
        success=True,
        data=data,
        message=message,
        request_id=request_id
    )
    return response.model_dump()


def create_error_response(
    error_message: str,
    error_code: Optional[str] = None,
    details: Optional[Dict[str, Any]] = None,
    request_id: Optional[str] = None,
    status_code: int = 400
) -> Dict[str, Any]:
    """
    Create a standardized error response.

    Args:
        error_message: The error message
        error_code: Optional error code
        details: Optional error details
        request_id: Optional request identifier
        status_code: HTTP status code

    Returns:
        Dictionary with standardized error response structure
    """
    error_info = {
        "message": error_message,
        "code": error_code,
        "details": details,
        "status_code": status_code
    }

    response = APIResponse(
        success=False,
        error=error_info,
        request_id=request_id
    )
    return response.model_dump()


def handle_not_found(
    item_type: str,
    item_id: Optional[str] = None,
    request_id: Optional[str] = None
) -> HTTPException:
    """
    Create a standardized not found response.

    Args:
        item_type: Type of item that was not found (e.g., "course", "student")
        item_id: ID of the item that was not found
        request_id: Optional request identifier

    Returns:
        HTTPException with 404 status code
    """
    message = f"{item_type.title()} not found"
    if item_id:
        message += f" with ID: {item_id}"

    logger.warning(f"Not found: {message}")

    error_response = create_error_response(
        error_message=message,
        error_code="NOT_FOUND",
        request_id=request_id,
        status_code=status.HTTP_404_NOT_FOUND
    )

    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=error_response
    )


def handle_validation_error(
    error_message: str,
    request_id: Optional[str] = None
) -> HTTPException:
    """
    Create a standardized validation error response.

    Args:
        error_message: The validation error message
        request_id: Optional request identifier

    Returns:
        HTTPException with 422 status code
    """
    logger.warning(f"Validation error: {error_message}")

    error_response = create_error_response(
        error_message=error_message,
        error_code="VALIDATION_ERROR",
        request_id=request_id,
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY
    )

    return HTTPException(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        detail=error_response
    )


def handle_unauthorized(
    error_message: str = "Unauthorized access",
    request_id: Optional[str] = None
) -> HTTPException:
    """
    Create a standardized unauthorized response.

    Args:
        error_message: The unauthorized error message
        request_id: Optional request identifier

    Returns:
        HTTPException with 401 status code
    """
    logger.warning(f"Unauthorized: {error_message}")

    error_response = create_error_response(
        error_message=error_message,
        error_code="UNAUTHORIZED",
        request_id=request_id,
        status_code=status.HTTP_401_UNAUTHORIZED
    )

    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=error_response
    )


def handle_forbidden(
    error_message: str = "Forbidden access",
    request_id: Optional[str] = None
) -> HTTPException:
    """
    Create a standardized forbidden response.

    Args:
        error_message: The forbidden error message
        request_id: Optional request identifier

    Returns:
        HTTPException with 403 status code
    """
    logger.warning(f"Forbidden: {error_message}")

    error_response = create_error_response(
        error_message=error_message,
        error_code="FORBIDDEN",
        request_id=request_id,
        status_code=status.HTTP_403_FORBIDDEN
    )

    return HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail=error_response
    )


def handle_internal_error(
    error_message: str = "Internal server error",
    request_id: Optional[str] = None
) -> HTTPException:
    """
    Create a standardized internal server error response.

    Args:
        error_message: The internal error message
        request_id: Optional request identifier

    Returns:
        HTTPException with 500 status code
    """
    logger.error(f"Internal error: {error_message}")

    error_response = create_error_response(
        error_message=error_message,
        error_code="INTERNAL_ERROR",
        request_id=request_id,
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
    )

    return HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail=error_response
    )


def format_paged_response(
    items: list,
    total: int,
    page: int,
    limit: int,
    request_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Format a standardized paged response.

    Args:
        items: List of items in the current page
        total: Total number of items
        page: Current page number
        limit: Number of items per page
        request_id: Optional request identifier

    Returns:
        Dictionary with paged response structure
    """
    total_pages = (total + limit - 1) // limit  # Ceiling division
    has_next = page < total_pages
    has_prev = page > 1

    data = {
        "items": items,
        "pagination": {
            "total": total,
            "page": page,
            "limit": limit,
            "total_pages": total_pages,
            "has_next": has_next,
            "has_prev": has_prev
        }
    }

    return create_success_response(
        data=data,
        request_id=request_id
    )


def validate_required_fields(data: Dict[str, Any], required_fields: list) -> list:
    """
    Validate that required fields are present in the data.

    Args:
        data: Dictionary containing the data to validate
        required_fields: List of required field names

    Returns:
        List of missing field names
    """
    missing_fields = []
    for field in required_fields:
        if field not in data or data[field] is None:
            missing_fields.append(field)
    return missing_fields


def validate_enum_value(value: str, enum_class: Any, field_name: str) -> bool:
    """
    Validate that a value is a valid enum value.

    Args:
        value: Value to validate
        enum_class: Enum class to validate against
        field_name: Name of the field for error messages

    Returns:
        True if valid, raises HTTPException if invalid
    """
    try:
        enum_class(value)
        return True
    except ValueError:
        raise handle_validation_error(
            f"Invalid {field_name}: {value}. Must be one of {[e.value for e in enum_class]}"
        )


# Common response messages
SUCCESS_MESSAGES = {
    "CREATED": "Resource created successfully",
    "UPDATED": "Resource updated successfully",
    "DELETED": "Resource deleted successfully",
    "FETCHED": "Resource fetched successfully",
    "PROCESSED": "Request processed successfully"
}

ERROR_MESSAGES = {
    "DUPLICATE": "Resource already exists",
    "DEPENDENCY_ERROR": "Cannot perform operation due to dependencies",
    "PERMISSION_DENIED": "Permission denied for this operation",
    "RATE_LIMIT_EXCEEDED": "Rate limit exceeded, please try again later"
}