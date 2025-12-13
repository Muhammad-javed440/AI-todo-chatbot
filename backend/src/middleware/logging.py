"""
Logging middleware for request/response tracking.
Logs all HTTP requests with timing information.
"""
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp
import logging
import time
from typing import Callable

logger = logging.getLogger(__name__)


class LoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware to log all HTTP requests and responses.
    Includes request method, path, status code, and duration.
    """

    def __init__(self, app: ASGIApp):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next: Callable):
        """
        Process request and log details.

        Args:
            request: Incoming HTTP request
            call_next: Next middleware or route handler

        Returns:
            Response from route handler
        """
        # Start timer
        start_time = time.time()

        # Log incoming request
        logger.info(
            f"Request: {request.method} {request.url.path} "
            f"(Client: {request.client.host if request.client else 'unknown'})"
        )

        # Process request
        response = await call_next(request)

        # Calculate duration
        duration = time.time() - start_time

        # Log response
        logger.info(
            f"Response: {request.method} {request.url.path} "
            f"[{response.status_code}] ({duration:.3f}s)"
        )

        # Add timing header
        response.headers["X-Process-Time"] = str(duration)

        return response
