"""
Chat API routes for natural language task management.
Provides conversational interface to task operations.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from typing import Optional, List, Dict, Any
from uuid import UUID
from pydantic import BaseModel, Field

from src.core.database import get_session
from src.core.repositories.task_repository import TaskRepository
from src.core.services.task_service import TaskService
from src.ai.chat_handler import ChatHandler

router = APIRouter()


# Request/Response Models
class ChatMessage(BaseModel):
    """Request model for chat message."""
    message: str = Field(min_length=1, max_length=1000, description="User's natural language message")
    conversation_history: Optional[List[Dict[str, str]]] = Field(
        default=None,
        description="Optional conversation context (last few messages)"
    )


class ChatResponse(BaseModel):
    """Response model for chat interaction."""
    response: str = Field(description="AI-generated response text")
    intent: str = Field(description="Recognized intent (CREATE_TASK, LIST_TASKS, etc.)")
    success: bool = Field(description="Whether the operation succeeded")
    data: Optional[Dict[str, Any]] = Field(default=None, description="Optional operation result data")


# Dependency: Get Chat Handler
def get_chat_handler(session: Session = Depends(get_session)) -> ChatHandler:
    """Dependency to get ChatHandler instance."""
    repository = TaskRepository(session)
    service = TaskService(repository)
    return ChatHandler(service)


# Temporary: Mock user ID (will be replaced with authentication in Phase 6)
def get_current_user_id() -> UUID:
    """Get current user ID from authentication."""
    # TODO: Replace with actual authentication in Phase 6
    return UUID("00000000-0000-0000-0000-000000000001")  # Mock user for MVP


@router.post(
    "/message",
    response_model=ChatResponse,
    summary="Send a chat message"
)
async def send_message(
    chat_message: ChatMessage,
    handler: ChatHandler = Depends(get_chat_handler),
    user_id: UUID = Depends(get_current_user_id)
):
    """
    Process a natural language chat message.

    The AI will recognize the user's intent and execute the appropriate
    task management operation (create, list, update, delete, complete).

    Supported commands:
    - **Create**: "Add task: buy groceries", "نیا کام: پریزنٹیشن تیار کریں"
    - **List**: "Show my tasks", "کام دکھائیں"
    - **Complete**: "Mark groceries as done", "مکمل: پریزنٹیشن"
    - **Delete**: "Delete the dentist task", "حذف کریں: دانتوں کا ڈاکٹر"
    - **Update**: "Change groceries to buy milk", "تبدیل کریں"

    Args:
        chat_message: User's message and optional conversation history
        handler: Chat handler instance
        user_id: Current user ID

    Returns:
        AI response with operation result

    Example:
        Request:
        ```json
        {
          "message": "Add task: prepare presentation",
          "conversation_history": []
        }
        ```

        Response:
        ```json
        {
          "response": "✓ Task created: prepare presentation",
          "intent": "CREATE_TASK",
          "success": true,
          "data": {
            "task": {
              "id": "...",
              "title": "prepare presentation",
              "status": "pending"
            }
          }
        }
        ```
    """
    try:
        result = await handler.handle_message(
            user_id=user_id,
            message=chat_message.message,
            conversation_history=chat_message.conversation_history
        )

        return ChatResponse(
            response=result["response"],
            intent=result["intent"],
            success=result["success"],
            data=result.get("data")
        )

    except Exception as e:
        # Log error but return user-friendly message
        import logging
        logging.error(f"Chat message error: {e}", exc_info=True)

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="I encountered an error processing your message. Please try again."
        )


@router.get(
    "/health",
    summary="Check chat service health"
)
async def chat_health():
    """
    Health check for chat service.

    Returns:
        Service status
    """
    return {
        "status": "healthy",
        "service": "chat",
        "ai_provider": "gemini",
        "features": [
            "intent_recognition",
            "multilingual (en, ur)",
            "task_management"
        ]
    }
