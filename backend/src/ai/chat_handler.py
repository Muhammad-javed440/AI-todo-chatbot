"""
Chat message handler for natural language task management.
Orchestrates intent recognition, task operations, and response formatting.
"""
from typing import Dict, Any, Optional, List
from uuid import UUID
import logging

from src.ai.intent.recognizer import intent_recognizer, Intent
from src.ai.response_formatter import response_formatter
from src.core.services.task_service import TaskService
from src.core.models.task import Task, TaskStatus

logger = logging.getLogger(__name__)


class ChatHandler:
    """Handles chat messages and executes task management operations."""

    def __init__(self, task_service: TaskService):
        """
        Initialize chat handler.

        Args:
            task_service: TaskService instance for task operations
        """
        self.task_service = task_service

    async def handle_message(
        self,
        user_id: UUID,
        message: str,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Process a user message and execute the appropriate action.

        Args:
            user_id: User UUID
            message: User's natural language message
            conversation_history: Optional conversation context

        Returns:
            Dict with:
                - response: AI-generated response text
                - intent: Recognized intent
                - success: Whether operation succeeded
                - data: Optional operation result (task, task list, etc.)

        Example:
            >>> result = await handler.handle_message(
            ...     user_id=uuid4(),
            ...     message="Add task: buy groceries"
            ... )
            >>> result["response"]  # "✓ Task created: buy groceries"
            >>> result["intent"]  # "CREATE_TASK"
        """
        try:
            # Recognize intent
            intent_result = await intent_recognizer.recognize(
                user_message=message,
                conversation_history=conversation_history
            )

            intent = intent_result["intent"]
            entities = intent_result["entities"]
            language = intent_result["language"]

            logger.info(f"Processing intent: {intent} for user {user_id}")

            # Route to appropriate handler
            if intent == Intent.CREATE_TASK:
                return await self._handle_create_task(user_id, entities, language)

            elif intent == Intent.LIST_TASKS:
                return await self._handle_list_tasks(user_id, entities, language)

            elif intent == Intent.UPDATE_TASK:
                return await self._handle_update_task(user_id, entities, language)

            elif intent == Intent.DELETE_TASK:
                return await self._handle_delete_task(user_id, entities, language)

            elif intent == Intent.COMPLETE_TASK:
                return await self._handle_complete_task(user_id, entities, language)

            else:  # AMBIGUOUS or unknown
                return {
                    "response": response_formatter.format_ambiguous(language),
                    "intent": str(intent),
                    "success": False,
                    "data": None
                }

        except Exception as e:
            logger.error(f"Error handling message: {e}", exc_info=True)
            return {
                "response": response_formatter.format_error(
                    suggestion="Try a simpler command like 'add task: task name'",
                    language="en"
                ),
                "intent": "ERROR",
                "success": False,
                "error": str(e)
            }

    async def _handle_create_task(
        self,
        user_id: UUID,
        entities: Dict[str, Any],
        language: str
    ) -> Dict[str, Any]:
        """Handle CREATE_TASK intent."""
        try:
            title = entities.get("title", "").strip()

            if not title:
                return {
                    "response": response_formatter.format_error(
                        suggestion="Please specify a task title",
                        language=language
                    ),
                    "intent": "CREATE_TASK",
                    "success": False
                }

            # Create task
            task = self.task_service.create_task(
                user_id=user_id,
                title=title,
                description=entities.get("description")
            )

            return {
                "response": response_formatter.format_task_created(task, language),
                "intent": "CREATE_TASK",
                "success": True,
                "data": {"task": task}
            }

        except Exception as e:
            logger.error(f"Error creating task: {e}")
            return {
                "response": response_formatter.format_error(
                    suggestion="Check the task title and try again",
                    language=language
                ),
                "intent": "CREATE_TASK",
                "success": False,
                "error": str(e)
            }

    async def _handle_list_tasks(
        self,
        user_id: UUID,
        entities: Dict[str, Any],
        language: str
    ) -> Dict[str, Any]:
        """Handle LIST_TASKS intent."""
        try:
            # Determine filter
            filter_value = entities.get("filter", "")
            status_filter = None
            filter_label = ""

            if "pending" in filter_value.lower() or "active" in filter_value.lower():
                status_filter = TaskStatus.PENDING
                filter_label = "pending" if language == "en" else "زیر التواء"
            elif "completed" in filter_value.lower() or "done" in filter_value.lower():
                status_filter = TaskStatus.COMPLETED
                filter_label = "completed" if language == "en" else "مکمل"

            # Get tasks
            tasks = self.task_service.list_tasks(
                user_id=user_id,
                status=status_filter
            )

            return {
                "response": response_formatter.format_task_list(tasks, language, filter_label),
                "intent": "LIST_TASKS",
                "success": True,
                "data": {"tasks": tasks, "count": len(tasks)}
            }

        except Exception as e:
            logger.error(f"Error listing tasks: {e}")
            return {
                "response": response_formatter.format_error(language=language),
                "intent": "LIST_TASKS",
                "success": False,
                "error": str(e)
            }

    async def _handle_update_task(
        self,
        user_id: UUID,
        entities: Dict[str, Any],
        language: str
    ) -> Dict[str, Any]:
        """Handle UPDATE_TASK intent."""
        try:
            task_ref = entities.get("task_reference", "").strip()
            new_title = entities.get("title")

            if not task_ref:
                return {
                    "response": response_formatter.format_error(
                        suggestion="Please specify which task to update",
                        language=language
                    ),
                    "intent": "UPDATE_TASK",
                    "success": False
                }

            # Find task by title (simple matching for MVP)
            all_tasks = self.task_service.list_tasks(user_id=user_id)
            task = self._find_task_by_reference(all_tasks, task_ref)

            if not task:
                return {
                    "response": response_formatter.format_task_not_found(language),
                    "intent": "UPDATE_TASK",
                    "success": False
                }

            # Update task
            updated_task = self.task_service.update_task(
                task_id=task.id,
                user_id=user_id,
                title=new_title
            )

            return {
                "response": response_formatter.format_task_updated(updated_task, language),
                "intent": "UPDATE_TASK",
                "success": True,
                "data": {"task": updated_task}
            }

        except Exception as e:
            logger.error(f"Error updating task: {e}")
            return {
                "response": response_formatter.format_error(language=language),
                "intent": "UPDATE_TASK",
                "success": False,
                "error": str(e)
            }

    async def _handle_delete_task(
        self,
        user_id: UUID,
        entities: Dict[str, Any],
        language: str
    ) -> Dict[str, Any]:
        """Handle DELETE_TASK intent."""
        try:
            task_ref = entities.get("task_reference", "").strip()

            if not task_ref:
                return {
                    "response": response_formatter.format_error(
                        suggestion="Please specify which task to delete",
                        language=language
                    ),
                    "intent": "DELETE_TASK",
                    "success": False
                }

            # Find task
            all_tasks = self.task_service.list_tasks(user_id=user_id)
            task = self._find_task_by_reference(all_tasks, task_ref)

            if not task:
                return {
                    "response": response_formatter.format_task_not_found(language),
                    "intent": "DELETE_TASK",
                    "success": False
                }

            # Store title before deletion
            task_title = task.title

            # Delete task
            deleted = self.task_service.delete_task(
                task_id=task.id,
                user_id=user_id
            )

            if not deleted:
                return {
                    "response": response_formatter.format_error(language=language),
                    "intent": "DELETE_TASK",
                    "success": False
                }

            # Create a mock task object for formatting
            deleted_task = Task(user_id=user_id, title=task_title, status=TaskStatus.PENDING)

            return {
                "response": response_formatter.format_task_deleted(deleted_task, language),
                "intent": "DELETE_TASK",
                "success": True,
                "data": {"task_id": str(task.id)}
            }

        except Exception as e:
            logger.error(f"Error deleting task: {e}")
            return {
                "response": response_formatter.format_error(language=language),
                "intent": "DELETE_TASK",
                "success": False,
                "error": str(e)
            }

    async def _handle_complete_task(
        self,
        user_id: UUID,
        entities: Dict[str, Any],
        language: str
    ) -> Dict[str, Any]:
        """Handle COMPLETE_TASK intent."""
        try:
            task_ref = entities.get("task_reference", "").strip()

            if not task_ref:
                return {
                    "response": response_formatter.format_error(
                        suggestion="Please specify which task to complete",
                        language=language
                    ),
                    "intent": "COMPLETE_TASK",
                    "success": False
                }

            # Find task
            all_tasks = self.task_service.list_tasks(user_id=user_id, status=TaskStatus.PENDING)
            task = self._find_task_by_reference(all_tasks, task_ref)

            if not task:
                return {
                    "response": response_formatter.format_task_not_found(language),
                    "intent": "COMPLETE_TASK",
                    "success": False
                }

            # Complete task
            completed_task = self.task_service.complete_task(
                task_id=task.id,
                user_id=user_id
            )

            return {
                "response": response_formatter.format_task_completed(completed_task, language),
                "intent": "COMPLETE_TASK",
                "success": True,
                "data": {"task": completed_task}
            }

        except Exception as e:
            logger.error(f"Error completing task: {e}")
            return {
                "response": response_formatter.format_error(language=language),
                "intent": "COMPLETE_TASK",
                "success": False,
                "error": str(e)
            }

    def _find_task_by_reference(self, tasks: List[Task], reference: str) -> Optional[Task]:
        """
        Find a task by reference (title substring or index).

        Args:
            tasks: List of tasks to search
            reference: Task reference (title or index number)

        Returns:
            Matching task or None
        """
        reference_lower = reference.lower()

        # Try to match by title (case-insensitive substring)
        for task in tasks:
            if reference_lower in task.title.lower():
                return task

        # Try to match by index (e.g., "first task", "task 1")
        try:
            # Extract number from reference
            import re
            numbers = re.findall(r'\d+', reference)
            if numbers:
                index = int(numbers[0]) - 1  # Convert to 0-based index
                if 0 <= index < len(tasks):
                    return tasks[index]
        except (ValueError, IndexError):
            pass

        return None
