"""
Error handling utilities for FastAPI application.
Provides custom exception classes and error response formatting.
"""
from fastapi import HTTPException, status
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)


class AppError(Exception):
    """Base exception class for application errors."""

    def __init__(
        self,
        message: str,
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        details: Optional[Dict[str, Any]] = None
    ):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class NotFoundError(AppError):
    """Resource not found error."""

    def __init__(self, resource: str, identifier: str):
        super().__init__(
            message=f"{resource} with ID '{identifier}' not found",
            status_code=status.HTTP_404_NOT_FOUND,
            details={"resource": resource, "id": identifier}
        )


class ValidationError(AppError):
    """Input validation error."""

    def __init__(self, message: str, field: Optional[str] = None):
        details = {"field": field} if field else {}
        super().__init__(
            message=message,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            details=details
        )


class AuthenticationError(AppError):
    """Authentication error."""

    def __init__(self, message: str = "Authentication required"):
        super().__init__(
            message=message,
            status_code=status.HTTP_401_UNAUTHORIZED
        )


class AuthorizationError(AppError):
    """Authorization error."""

    def __init__(self, message: str = "Permission denied"):
        super().__init__(
            message=message,
            status_code=status.HTTP_403_FORBIDDEN
        )


class ServiceUnavailableError(AppError):
    """External service unavailable error."""

    def __init__(self, service: str, message: Optional[str] = None):
        super().__init__(
            message=message or f"{service} service is currently unavailable",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            details={"service": service}
        )


class RateLimitError(AppError):
    """Rate limit exceeded error."""

    def __init__(self, retry_after: Optional[int] = None):
        super().__init__(
            message="Rate limit exceeded. Please try again later.",
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            details={"retry_after": retry_after} if retry_after else {}
        )


def format_error_response(
    message: str,
    status_code: int,
    details: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Format error response in consistent structure.

    Args:
        message: Error message
        status_code: HTTP status code
        details: Optional additional details

    Returns:
        Formatted error response dict

    Example:
        >>> format_error_response("Task not found", 404, {"task_id": "123"})
        {
            "error": {
                "message": "Task not found",
                "status_code": 404,
                "details": {"task_id": "123"}
            }
        }
    """
    response = {
        "error": {
            "message": message,
            "status_code": status_code
        }
    }

    if details:
        response["error"]["details"] = details

    return response


def handle_app_error(error: AppError) -> HTTPException:
    """
    Convert AppError to HTTPException for FastAPI.

    Args:
        error: Application error instance

    Returns:
        HTTPException with formatted detail
    """
    logger.error(
        f"Application error: {error.message} "
        f"(status={error.status_code}, details={error.details})"
    )

    return HTTPException(
        status_code=error.status_code,
        detail=format_error_response(
            message=error.message,
            status_code=error.status_code,
            details=error.details
        )["error"]
    )


def handle_unexpected_error(error: Exception) -> HTTPException:
    """
    Handle unexpected exceptions.

    Args:
        error: Unexpected exception

    Returns:
        HTTPException with generic error message
    """
    logger.exception(f"Unexpected error: {error}")

    return HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail=format_error_response(
            message="An unexpected error occurred. Please try again later.",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )["error"]
    )


# Error handler decorator for route functions
def with_error_handling(func):
    """
    Decorator to add error handling to route functions.

    Usage:
        @app.get("/items/{item_id}")
        @with_error_handling
        async def get_item(item_id: str):
            # Your code here
            pass
    """
    async def wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)
        except AppError as e:
            raise handle_app_error(e)
        except Exception as e:
            raise handle_unexpected_error(e)

    return wrapper
