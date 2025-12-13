"""
Task service for business logic.
Handles task operations with validation and business rules.
"""
from typing import List, Optional
from uuid import UUID
from datetime import datetime

from src.core.models.task import Task, TaskStatus
from src.core.repositories.task_repository import TaskRepository


class TaskService:
    """Service layer for task business logic."""

    def __init__(self, repository: TaskRepository):
        """
        Initialize service with repository.

        Args:
            repository: TaskRepository instance
        """
        self.repository = repository

    def create_task(
        self,
        user_id: UUID,
        title: str,
        description: Optional[str] = None
    ) -> Task:
        """
        Create a new task with validation.

        Args:
            user_id: Owner user ID
            title: Task title (1-500 characters)
            description: Optional task description

        Returns:
            Created task

        Raises:
            ValueError: If validation fails
        """
        # Validate title
        title = title.strip()
        if not title:
            raise ValueError("Task title cannot be empty")
        if len(title) > 500:
            raise ValueError("Task title cannot exceed 500 characters")

        # Validate description
        if description is not None:
            if len(description) > 5000:
                raise ValueError("Task description cannot exceed 5000 characters")

        # Create task
        task = Task(
            user_id=user_id,
            title=title,
            description=description,
            status=TaskStatus.PENDING
        )

        return self.repository.create(task)

    def get_task(self, task_id: UUID, user_id: UUID) -> Optional[Task]:
        """
        Get a task by ID with ownership verification.

        Args:
            task_id: Task UUID
            user_id: User UUID for ownership check

        Returns:
            Task if found and owned by user, None otherwise
        """
        return self.repository.get_by_id(task_id, user_id)

    def list_tasks(
        self,
        user_id: UUID,
        status: Optional[TaskStatus] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Task]:
        """
        List tasks for a user with optional filtering.

        Args:
            user_id: User UUID
            status: Optional status filter (pending, completed)
            limit: Maximum number of results
            offset: Number of results to skip

        Returns:
            List of tasks
        """
        return self.repository.get_all_by_user(
            user_id=user_id,
            status=status,
            limit=limit,
            offset=offset
        )

    def update_task(
        self,
        task_id: UUID,
        user_id: UUID,
        title: Optional[str] = None,
        description: Optional[str] = None
    ) -> Optional[Task]:
        """
        Update task content with validation.

        Args:
            task_id: Task UUID
            user_id: User UUID for ownership check
            title: New title (optional)
            description: New description (optional)

        Returns:
            Updated task if found, None otherwise

        Raises:
            ValueError: If validation fails
        """
        task = self.repository.get_by_id(task_id, user_id)
        if task is None:
            return None

        # Validate and update title
        if title is not None:
            title = title.strip()
            if not title:
                raise ValueError("Task title cannot be empty")
            if len(title) > 500:
                raise ValueError("Task title cannot exceed 500 characters")

        # Validate description
        if description is not None and len(description) > 5000:
            raise ValueError("Task description cannot exceed 5000 characters")

        # Update task
        task.update_content(title=title, description=description)

        return self.repository.update(task)

    def complete_task(self, task_id: UUID, user_id: UUID) -> Optional[Task]:
        """
        Mark a task as completed.

        Args:
            task_id: Task UUID
            user_id: User UUID for ownership check

        Returns:
            Completed task if found, None otherwise
        """
        task = self.repository.get_by_id(task_id, user_id)
        if task is None:
            return None

        if task.status == TaskStatus.COMPLETED:
            return task  # Already completed

        task.complete()
        return self.repository.update(task)

    def reopen_task(self, task_id: UUID, user_id: UUID) -> Optional[Task]:
        """
        Reopen a completed task.

        Args:
            task_id: Task UUID
            user_id: User UUID for ownership check

        Returns:
            Reopened task if found, None otherwise
        """
        task = self.repository.get_by_id(task_id, user_id)
        if task is None:
            return None

        if task.status == TaskStatus.PENDING:
            return task  # Already pending

        task.reopen()
        return self.repository.update(task)

    def delete_task(self, task_id: UUID, user_id: UUID) -> bool:
        """
        Delete a task.

        Args:
            task_id: Task UUID
            user_id: User UUID for ownership check

        Returns:
            True if deleted, False if not found
        """
        return self.repository.delete(task_id, user_id)

    def get_pending_tasks(self, user_id: UUID) -> List[Task]:
        """
        Get all pending tasks for a user.

        Args:
            user_id: User UUID

        Returns:
            List of pending tasks
        """
        return self.repository.get_pending_tasks(user_id)

    def get_completed_tasks(self, user_id: UUID) -> List[Task]:
        """
        Get all completed tasks for a user.

        Args:
            user_id: User UUID

        Returns:
            List of completed tasks
        """
        return self.repository.get_completed_tasks(user_id)
