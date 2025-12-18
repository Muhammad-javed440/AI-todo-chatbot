"""
Task service for business logic.
Handles task operations with validation and business rules.
"""
from typing import List, Optional, Tuple
from uuid import UUID
from datetime import datetime

from src.core.models.task import Task, TaskStatus, TaskPriority, RecurrenceFrequency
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
        description: Optional[str] = None,
        priority: Optional[str] = None,
        tags: Optional[List[str]] = None,
        due_date: Optional[datetime] = None,
        recurrence_frequency: Optional[str] = None,
        recurrence_interval: int = 1,
        recurrence_end_date: Optional[datetime] = None
    ) -> Task:
        """
        Create a new task with all supported fields and validation.

        Args:
            user_id: Owner user ID
            title: Task title (1-500 characters)
            description: Optional task description
            priority: Optional priority (high, medium, low)
            tags: Optional list of tags
            due_date: Optional due date
            recurrence_frequency: Optional recurrence (daily, weekly, monthly)
            recurrence_interval: Recurrence interval (default 1)
            recurrence_end_date: Optional end date for recurrence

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

        # Convert string enums to model enums
        task_priority = TaskPriority(priority) if priority else None
        task_recurrence = RecurrenceFrequency(recurrence_frequency) if recurrence_frequency else None

        # Validate tags
        if tags and len(tags) > 10:
            raise ValueError("Maximum 10 tags allowed")

        # Create task
        task = Task(
            user_id=user_id,
            title=title,
            description=description,
            status=TaskStatus.PENDING,
            priority=task_priority,
            tags=tags or [],
            due_date=due_date,
            recurrence_frequency=task_recurrence,
            recurrence_interval=recurrence_interval,
            recurrence_end_date=recurrence_end_date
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
        description: Optional[str] = None,
        priority: Optional[str] = None,
        tags: Optional[List[str]] = None,
        due_date: Optional[datetime] = None,
        recurrence_frequency: Optional[str] = None,
        recurrence_interval: Optional[int] = None,
        recurrence_end_date: Optional[datetime] = None
    ) -> Optional[Task]:
        """
        Update task with validation.

        Args:
            task_id: Task UUID
            user_id: User UUID for ownership check
            title: New title (optional)
            description: New description (optional)
            priority: New priority (optional)
            tags: New tags list (optional)
            due_date: New due date (optional)
            recurrence_frequency: New recurrence frequency (optional)
            recurrence_interval: New recurrence interval (optional)
            recurrence_end_date: New recurrence end date (optional)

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
            task.title = title

        # Validate and update description
        if description is not None:
            if len(description) > 5000:
                raise ValueError("Task description cannot exceed 5000 characters")
            task.description = description

        # Update priority
        if priority is not None:
            task.priority = TaskPriority(priority)

        # Update tags
        if tags is not None:
            if len(tags) > 10:
                raise ValueError("Maximum 10 tags allowed")
            task.tags = tags

        # Update due date
        if due_date is not None:
            task.due_date = due_date

        # Update recurrence
        if recurrence_frequency is not None:
            task.recurrence_frequency = RecurrenceFrequency(recurrence_frequency)
        if recurrence_interval is not None:
            task.recurrence_interval = recurrence_interval
        if recurrence_end_date is not None:
            task.recurrence_end_date = recurrence_end_date

        task.updated_at = datetime.utcnow()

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

    def complete_recurring_task(self, task_id: UUID, user_id: UUID) -> Tuple[Task, Optional[Task]]:
        """
        Complete a recurring task and create next instance if applicable.

        Args:
            task_id: Task UUID
            user_id: User UUID for ownership check

        Returns:
            Tuple of (completed_task, next_task_instance)
        """
        task = self.repository.get_by_id(task_id, user_id)
        if task is None:
            raise ValueError("Task not found")

        # Complete current task
        task.complete()
        completed_task = self.repository.update(task)

        # If recurring, create next instance
        next_task = None
        if task.recurrence_frequency:
            next_task = self._create_next_recurring_instance(task)

        return completed_task, next_task

    def _create_next_recurring_instance(self, template: Task) -> Optional[Task]:
        """
        Create next instance of a recurring task.

        Args:
            template: The template task (current instance)

        Returns:
            Next task instance or None if recurrence ended
        """
        from dateutil.relativedelta import relativedelta

        if not template.due_date or not template.recurrence_frequency:
            return None

        # Calculate next due date
        if template.recurrence_frequency == RecurrenceFrequency.DAILY:
            next_due = template.due_date + relativedelta(days=template.recurrence_interval)
        elif template.recurrence_frequency == RecurrenceFrequency.WEEKLY:
            next_due = template.due_date + relativedelta(weeks=template.recurrence_interval)
        else:  # MONTHLY
            next_due = template.due_date + relativedelta(months=template.recurrence_interval)

        # Check if past end date
        if template.recurrence_end_date and next_due > template.recurrence_end_date:
            return None

        # Create new task instance
        next_task = Task(
            user_id=template.user_id,
            title=template.title,
            description=template.description,
            priority=template.priority,
            tags=template.tags,
            due_date=next_due,
            recurrence_frequency=template.recurrence_frequency,
            recurrence_interval=template.recurrence_interval,
            recurrence_end_date=template.recurrence_end_date,
            parent_task_id=template.id
        )

        return self.repository.create(next_task)
