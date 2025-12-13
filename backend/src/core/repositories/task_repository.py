"""
Task repository for database operations.
Handles CRUD operations for tasks.
"""
from sqlmodel import Session, select, and_
from typing import List, Optional
from uuid import UUID

from src.core.models.task import Task, TaskStatus


class TaskRepository:
    """Repository for Task entity database operations."""

    def __init__(self, session: Session):
        """
        Initialize repository with database session.

        Args:
            session: SQLModel database session
        """
        self.session = session

    def create(self, task: Task) -> Task:
        """
        Create a new task.

        Args:
            task: Task instance to create

        Returns:
            Created task with generated ID
        """
        self.session.add(task)
        self.session.commit()
        self.session.refresh(task)
        return task

    def get_by_id(self, task_id: UUID, user_id: UUID) -> Optional[Task]:
        """
        Get a task by ID, ensuring it belongs to the user.

        Args:
            task_id: Task UUID
            user_id: User UUID for ownership verification

        Returns:
            Task if found and belongs to user, None otherwise
        """
        statement = select(Task).where(
            and_(
                Task.id == task_id,
                Task.user_id == user_id
            )
        )
        return self.session.exec(statement).first()

    def get_all_by_user(
        self,
        user_id: UUID,
        status: Optional[TaskStatus] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Task]:
        """
        Get all tasks for a user with optional filtering.

        Args:
            user_id: User UUID
            status: Optional status filter
            limit: Maximum number of results
            offset: Number of results to skip

        Returns:
            List of tasks
        """
        statement = select(Task).where(Task.user_id == user_id)

        if status is not None:
            statement = statement.where(Task.status == status)

        statement = statement.order_by(Task.created_at.desc())
        statement = statement.offset(offset).limit(limit)

        return list(self.session.exec(statement).all())

    def update(self, task: Task) -> Task:
        """
        Update an existing task.

        Args:
            task: Task instance with updated fields

        Returns:
            Updated task
        """
        self.session.add(task)
        self.session.commit()
        self.session.refresh(task)
        return task

    def delete(self, task_id: UUID, user_id: UUID) -> bool:
        """
        Delete a task by ID, ensuring it belongs to the user.

        Args:
            task_id: Task UUID
            user_id: User UUID for ownership verification

        Returns:
            True if deleted, False if not found
        """
        task = self.get_by_id(task_id, user_id)
        if task is None:
            return False

        self.session.delete(task)
        self.session.commit()
        return True

    def get_pending_tasks(self, user_id: UUID) -> List[Task]:
        """
        Get all pending tasks for a user.

        Args:
            user_id: User UUID

        Returns:
            List of pending tasks
        """
        return self.get_all_by_user(user_id, status=TaskStatus.PENDING)

    def get_completed_tasks(self, user_id: UUID) -> List[Task]:
        """
        Get all completed tasks for a user.

        Args:
            user_id: User UUID

        Returns:
            List of completed tasks
        """
        return self.get_all_by_user(user_id, status=TaskStatus.COMPLETED)
