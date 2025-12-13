"""
SQLModel base configuration and model imports.
This module provides the base for all database models.
"""
from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime
import uuid


# BaseModel is not needed - each model defines its own fields


# Import all models here for Alembic autogenerate
from .task import Task, TaskStatus
from .user import User, Language
from .conversation import ConversationContext
# Future imports:
# from .reminder import Reminder
# from .recurrence import RecurrencePattern

__all__ = [
    "SQLModel",
    "Field",
    "Task",
    "TaskStatus",
    "User",
    "Language",
    "ConversationContext",
]
