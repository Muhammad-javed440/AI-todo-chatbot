"""
User model for authentication and personalization.
Represents system users with security credentials and preferences.
"""
from __future__ import annotations

from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime
from uuid import UUID, uuid4
from enum import Enum

if TYPE_CHECKING:
    from .task import Task
    from .conversation import ConversationContext


class Language(str, Enum):
    """Supported languages."""
    ENGLISH = "en"
    URDU = "ur"


class User(SQLModel, table=True):
    """
    User entity for authentication and task ownership.

    Phase 1 (MVP): Basic fields for task ownership
    Phase 6 will add: email_verified, failed_login_attempts, locked_until, etc.
    """
    __tablename__ = "users"

    # Primary Key
    id: UUID = Field(
        default_factory=uuid4,
        primary_key=True,
        nullable=False
    )

    # Authentication
    email: str = Field(
        max_length=255,
        nullable=False,
        unique=True,
        index=True
    )

    password_hash: str = Field(
        max_length=255,
        nullable=False
    )

    # Preferences
    preferred_language: Language = Field(
        default=Language.ENGLISH,
        nullable=False
    )

    # Status Flags
    is_active: bool = Field(
        default=True,
        nullable=False
    )

    # Timestamps
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False
    )

    last_login_at: Optional[datetime] = Field(
        default=None
    )

    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False
    )

    # Relationships disabled for MVP (causing compatibility issues)
    # tasks: List[Task] = Relationship(back_populates="user")
    # conversation_contexts: List[ConversationContext] = Relationship(back_populates="user")

    class Config:
        from_attributes = True

    def update_last_login(self) -> None:
        """Update last login timestamp."""
        self.last_login_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
