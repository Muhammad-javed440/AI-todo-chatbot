"""
Task API routes for CRUD operations.
Provides REST endpoints for task management.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel, Field, field_serializer
from datetime import datetime

from src.core.database import get_session
from src.core.repositories.task_repository import TaskRepository
from src.core.services.task_service import TaskService
from src.core.models.task import Task, TaskStatus

router = APIRouter()


# Request/Response Models
class TaskCreate(BaseModel):
    """Request model for creating a task."""
    title: str = Field(min_length=1, max_length=500)
    description: Optional[str] = Field(default=None, max_length=5000)


class TaskUpdate(BaseModel):
    """Request model for updating a task."""
    title: Optional[str] = Field(default=None, min_length=1, max_length=500)
    description: Optional[str] = Field(default=None, max_length=5000)


class TaskResponse(BaseModel):
    """Response model for a task."""
    id: str
    user_id: str
    title: str
    description: Optional[str]
    status: TaskStatus
    created_at: str
    completed_at: Optional[str]
    updated_at: str

    class Config:
        from_attributes = True

    @classmethod
    def from_task(cls, task: Task) -> 'TaskResponse':
        """Create TaskResponse from Task model with proper serialization."""
        return cls(
            id=str(task.id),
            user_id=str(task.user_id),
            title=task.title,
            description=task.description,
            status=task.status,
            created_at=task.created_at.isoformat(),
            completed_at=task.completed_at.isoformat() if task.completed_at else None,
            updated_at=task.updated_at.isoformat()
        )


# Dependency: Get Task Service
def get_task_service(session: Session = Depends(get_session)) -> TaskService:
    """Dependency to get TaskService instance."""
    repository = TaskRepository(session)
    return TaskService(repository)


# Temporary: Mock user ID (will be replaced with authentication in Phase 6)
def get_current_user_id() -> UUID:
    """Get current user ID from authentication."""
    # TODO: Replace with actual authentication in Phase 6
    from uuid import uuid4
    return UUID("00000000-0000-0000-0000-000000000001")  # Mock user for MVP


@router.post(
    "/",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task"
)
async def create_task(
    task_data: TaskCreate,
    service: TaskService = Depends(get_task_service),
    user_id: UUID = Depends(get_current_user_id)
):
    """
    Create a new task.

    Args:
        task_data: Task creation data
        service: Task service instance
        user_id: Current user ID

    Returns:
        Created task

    Raises:
        400: Validation error
    """
    try:
        task = service.create_task(
            user_id=user_id,
            title=task_data.title,
            description=task_data.description
        )
        return TaskResponse.from_task(task)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get(
    "/",
    response_model=List[TaskResponse],
    summary="List all tasks"
)
async def list_tasks(
    status_filter: Optional[TaskStatus] = None,
    limit: int = 100,
    offset: int = 0,
    service: TaskService = Depends(get_task_service),
    user_id: UUID = Depends(get_current_user_id)
):
    """
    List tasks with optional filtering.

    Args:
        status_filter: Filter by task status (pending or completed)
        limit: Maximum number of results
        offset: Number of results to skip
        service: Task service instance
        user_id: Current user ID

    Returns:
        List of tasks
    """
    tasks = service.list_tasks(
        user_id=user_id,
        status=status_filter,
        limit=limit,
        offset=offset
    )
    return [TaskResponse.from_task(task) for task in tasks]


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Get a task by ID"
)
async def get_task(
    task_id: UUID,
    service: TaskService = Depends(get_task_service),
    user_id: UUID = Depends(get_current_user_id)
):
    """
    Get a specific task by ID.

    Args:
        task_id: Task UUID
        service: Task service instance
        user_id: Current user ID

    Returns:
        Task details

    Raises:
        404: Task not found
    """
    task = service.get_task(task_id, user_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    return TaskResponse.from_task(task)


@router.patch(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Update a task"
)
async def update_task(
    task_id: UUID,
    task_data: TaskUpdate,
    service: TaskService = Depends(get_task_service),
    user_id: UUID = Depends(get_current_user_id)
):
    """
    Update a task.

    Args:
        task_id: Task UUID
        task_data: Task update data
        service: Task service instance
        user_id: Current user ID

    Returns:
        Updated task

    Raises:
        404: Task not found
        400: Validation error
    """
    try:
        task = service.update_task(
            task_id=task_id,
            user_id=user_id,
            title=task_data.title,
            description=task_data.description
        )
        if task is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )
        return TaskResponse.from_task(task)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post(
    "/{task_id}/complete",
    response_model=TaskResponse,
    summary="Mark a task as complete"
)
async def complete_task(
    task_id: UUID,
    service: TaskService = Depends(get_task_service),
    user_id: UUID = Depends(get_current_user_id)
):
    """
    Mark a task as completed.

    Args:
        task_id: Task UUID
        service: Task service instance
        user_id: Current user ID

    Returns:
        Completed task

    Raises:
        404: Task not found
    """
    task = service.complete_task(task_id, user_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    return TaskResponse.from_task(task)


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a task"
)
async def delete_task(
    task_id: UUID,
    service: TaskService = Depends(get_task_service),
    user_id: UUID = Depends(get_current_user_id)
):
    """
    Delete a task.

    Args:
        task_id: Task UUID
        service: Task service instance
        user_id: Current user ID

    Raises:
        404: Task not found
    """
    deleted = service.delete_task(task_id, user_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
