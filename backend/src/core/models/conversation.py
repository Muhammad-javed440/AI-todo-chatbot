"""
ConversationContext model for chat session management.
Maintains multi-turn conversation state for natural language interactions.
"""
from __future__ import annotations

from sqlmodel import SQLModel, Field, Relationship, Column
from sqlalchemy import ARRAY, JSON
from typing import Optional, List, Dict, Any, TYPE_CHECKING
from datetime import datetime, timedelta
from uuid import UUID, uuid4
from enum import Enum

if TYPE_CHECKING:
    from .user import User


class Language(str, Enum):
    """Supported languages."""
    ENGLISH = "en"
    URDU = "ur"


class ConversationContext(SQLModel, table=True):
    """
    Conversation context for maintaining chat session state.

    Stores recent message history and referenced tasks to enable
    multi-turn conversations with contextual understanding.
    """
    __tablename__ = "conversation_contexts"

    # Primary Key
    id: UUID = Field(
        default_factory=uuid4,
        primary_key=True,
        nullable=False
    )

    # Session Identification
    session_id: str = Field(
        max_length=255,
        nullable=False,
        unique=True,
        index=True
    )

    # Foreign Keys
    user_id: UUID = Field(
        foreign_key="users.id",
        nullable=False,
        index=True
    )

    # Context Data
    active_language: Language = Field(
        nullable=False
    )

    message_history: List[Dict[str, Any]] = Field(
        default_factory=list,
        sa_column=Column(JSON, nullable=False)
    )

    referenced_tasks: List[str] = Field(
        default_factory=list,
        sa_column=Column(JSON, nullable=False)
    )

    # Timestamps
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False
    )

    last_activity_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
        index=True
    )

    expires_at: datetime = Field(
        default_factory=lambda: datetime.utcnow() + timedelta(minutes=30),
        nullable=False,
        index=True
    )

    # Relationships disabled for MVP (causing compatibility issues)
    # user: Optional[User] = Relationship(back_populates="conversation_contexts")

    class Config:
        from_attributes = True

    def add_message(self, role: str, content: str, language: str) -> None:
        """
        Add a message to the conversation history.

        Maintains a maximum of 10 messages (5 turns) using FIFO pruning.

        Args:
            role: "user" or "assistant"
            content: Message text
            language: "en" or "ur"
        """
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat(),
            "language": language
        }

        self.message_history.append(message)

        # Prune to last 10 messages
        if len(self.message_history) > 10:
            self.message_history = self.message_history[-10:]

        self.update_activity()

    def add_referenced_task(self, task_id: str) -> None:
        """
        Add a task ID to the referenced tasks list.

        Maintains a maximum of 10 task IDs using FIFO pruning.

        Args:
            task_id: UUID of the referenced task
        """
        if task_id not in self.referenced_tasks:
            self.referenced_tasks.append(task_id)

        # Prune to last 10 tasks
        if len(self.referenced_tasks) > 10:
            self.referenced_tasks = self.referenced_tasks[-10:]

        self.update_activity()

    def update_activity(self) -> None:
        """Update last activity and extend expiration."""
        self.last_activity_at = datetime.utcnow()
        self.expires_at = datetime.utcnow() + timedelta(minutes=30)

    def is_expired(self) -> bool:
        """Check if the session has expired."""
        return datetime.utcnow() > self.expires_at

    def get_recent_messages(self, count: int = 5) -> List[Dict[str, Any]]:
        """Get the N most recent messages."""
        return self.message_history[-count:] if self.message_history else []
