"""
Authentication middleware for session validation.
Validates session tokens from Redis and attaches user context.
"""
from fastapi import Request, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
import redis
import json

from src.config import settings

# Initialize Redis client
redis_client = redis.from_url(settings.redis_url, decode_responses=True)

# HTTP Bearer token scheme
security = HTTPBearer(auto_error=False)


async def get_current_user_id(
    credentials: Optional[HTTPAuthorizationCredentials] = None
) -> Optional[str]:
    """
    Extract and validate session token from Authorization header.

    Args:
        credentials: HTTP Bearer credentials

    Returns:
        User ID if valid session exists, None otherwise

    Raises:
        HTTPException: If token is invalid or session expired
    """
    if not credentials:
        return None

    token = credentials.credentials

    try:
        # Retrieve session from Redis
        session_key = f"session:{token}"
        session_data = redis_client.get(session_key)

        if not session_data:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired session"
            )

        # Parse session data
        session = json.loads(session_data)
        user_id = session.get("user_id")

        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid session format"
            )

        return user_id

    except json.JSONDecodeError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Malformed session data"
        )
    except redis.RedisError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Session service unavailable"
        )


async def require_authentication(
    credentials: HTTPAuthorizationCredentials = security
) -> str:
    """
    Dependency that requires valid authentication.

    Usage:
        @app.get("/protected")
        def protected_route(user_id: str = Depends(require_authentication)):
            ...

    Args:
        credentials: HTTP Bearer credentials

    Returns:
        User ID

    Raises:
        HTTPException: If not authenticated
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"}
        )

    user_id = await get_current_user_id(credentials)

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return user_id


def create_session(user_id: str) -> str:
    """
    Create a new session token and store in Redis.

    Args:
        user_id: User ID to associate with session

    Returns:
        Session token
    """
    import secrets

    # Generate secure random token
    token = secrets.token_urlsafe(32)

    # Store session in Redis with TTL
    session_key = f"session:{token}"
    session_data = json.dumps({"user_id": user_id})
    redis_client.setex(
        session_key,
        settings.session_max_age,
        session_data
    )

    return token


def destroy_session(token: str) -> None:
    """
    Destroy a session by removing it from Redis.

    Args:
        token: Session token to destroy
    """
    session_key = f"session:{token}"
    redis_client.delete(session_key)
