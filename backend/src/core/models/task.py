"""
Task model for todo items.
Represents user tasks with status tracking and lifecycle management.
"""
from __future__ import annotations

from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import Column, JSON
from typing import Optional, TYPE_CHECKING, List
from datetime import datetime
from uuid import UUID, uuid4
from enum import Enum

if TYPE_CHECKING:
    from .user import User


class TaskStatus(str, Enum):
    """Task status enumeration."""
    PENDING = "pending"
    COMPLETED = "completed"


class TaskPriority(str, Enum):
    """Task priority levels."""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class RecurrenceFrequency(str, Enum):
    """Recurrence frequency options."""
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"


class Task(SQLModel, table=True):
    """
    Task entity representing a todo item.

    Phase 1 (MVP): Basic fields for CRUD operations
    Future phases will add: priority, tags, due_date, recurrence
    """
    __tablename__ = "tasks"

    # Primary Key
    id: UUID = Field(
        default_factory=uuid4,
        primary_key=True,
        nullable=False
    )

    # Foreign Keys
    user_id: UUID = Field(
        foreign_key="users.id",
        nullable=False,
        index=True
    )

    # Core Fields
    title: str = Field(
        min_length=1,
        max_length=500,
        nullable=False
    )

    description: Optional[str] = Field(
        default=None,
        max_length=5000
    )

    status: TaskStatus = Field(
        default=TaskStatus.PENDING,
        nullable=False
    )

    # Timestamps
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False
    )

    completed_at: Optional[datetime] = Field(
        default=None
    )

    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False
    )

    # Priority & Organization
    priority: Optional[TaskPriority] = Field(default=None)
    tags: Optional[List[str]] = Field(default=None, sa_column=Column(JSON))

    # Due Dates & Reminders
    due_date: Optional[datetime] = Field(default=None)

    # Recurrence
    recurrence_frequency: Optional[RecurrenceFrequency] = Field(default=None)
    recurrence_interval: int = Field(default=1)
    recurrence_end_date: Optional[datetime] = Field(default=None)
    parent_task_id: Optional[UUID] = Field(default=None, foreign_key="tasks.id")

    # Relationships
    # user: Optional[User] = Relationship(back_populates="tasks")  # Disabled for MVP

    class Config:
        from_attributes = True

    def complete(self) -> None:
        """Mark task as completed."""
        self.status = TaskStatus.COMPLETED
        self.completed_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()

    def reopen(self) -> None:
        """Reopen a completed task."""
        self.status = TaskStatus.PENDING
        self.completed_at = None
        self.updated_at = datetime.utcnow()

    def update_content(self, title: Optional[str] = None, description: Optional[str] = None) -> None:
        """Update task content."""
        if title is not None:
            self.title = title
        if description is not None:
            self.description = description
        self.updated_at = datetime.utcnow()
