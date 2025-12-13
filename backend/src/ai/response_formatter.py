"""
Response formatter for generating AI responses.
Formats responses in the appropriate language with templates.
"""
from typing import Dict, Any, List, Optional
import logging

from src.core.models.task import Task
from src.ai.prompts import get_response_prompt

logger = logging.getLogger(__name__)


class ResponseFormatter:
    """Formats AI responses with language matching and templates."""

    # Response templates
    TEMPLATES = {
        "en": {
            "task_created": "✓ Task created: {title}",
            "task_created_with_details": "✓ Task created: {title}\nPriority: {priority}\nDue: {due_date}",
            "task_completed": "✓ Marked as complete: {title}",
            "task_deleted": "✓ Deleted: {title}",
            "task_updated": "✓ Updated: {title}",
            "task_list_empty": "You have no {filter} tasks",
            "task_list": "You have {count} {filter}task(s):\n{list}",
            "task_not_found": "I couldn't find that task. Please try again.",
            "error": "I couldn't process that. Please try: {suggestion}",
            "ambiguous": "I'm not sure what you want to do. Could you rephrase that?",
        },
        "ur": {
            "task_created": "✓ کام بنایا گیا: {title}",
            "task_created_with_details": "✓ کام بنایا گیا: {title}\nترجیح: {priority}\nآخری تاریخ: {due_date}",
            "task_completed": "✓ مکمل کیا گیا: {title}",
            "task_deleted": "✓ حذف کیا گیا: {title}",
            "task_updated": "✓ تبدیل کیا گیا: {title}",
            "task_list_empty": "آپ کے پاس کوئی {filter} کام نہیں ہے",
            "task_list": "آپ کے {count} {filter}کام ہیں:\n{list}",
            "task_not_found": "میں وہ کام نہیں ڈھونڈ سکا۔ براہ کرم دوبارہ کوشش کریں۔",
            "error": "میں اسے سمجھ نہیں سکا۔ براہ کرم کوشش کریں: {suggestion}",
            "ambiguous": "مجھے یقین نہیں کہ آپ کیا کرنا چاہتے ہیں۔ کیا آپ دوبارہ کہہ سکتے ہیں؟",
        }
    }

    @classmethod
    def format_task_created(
        cls,
        task: Task,
        language: str = "en",
        include_details: bool = False
    ) -> str:
        """
        Format task creation success message.

        Args:
            task: Created task
            language: Response language ('en' or 'ur')
            include_details: Include priority and due date if available

        Returns:
            Formatted message
        """
        templates = cls.TEMPLATES.get(language, cls.TEMPLATES["en"])

        if include_details and hasattr(task, 'priority'):
            return templates["task_created_with_details"].format(
                title=task.title,
                priority=getattr(task, 'priority', 'medium'),
                due_date=getattr(task, 'due_date', 'Not set')
            )

        return templates["task_created"].format(title=task.title)

    @classmethod
    def format_task_completed(cls, task: Task, language: str = "en") -> str:
        """Format task completion message."""
        templates = cls.TEMPLATES.get(language, cls.TEMPLATES["en"])
        return templates["task_completed"].format(title=task.title)

    @classmethod
    def format_task_deleted(cls, task: Task, language: str = "en") -> str:
        """Format task deletion message."""
        templates = cls.TEMPLATES.get(language, cls.TEMPLATES["en"])
        return templates["task_deleted"].format(title=task.title)

    @classmethod
    def format_task_updated(cls, task: Task, language: str = "en") -> str:
        """Format task update message."""
        templates = cls.TEMPLATES.get(language, cls.TEMPLATES["en"])
        return templates["task_updated"].format(title=task.title)

    @classmethod
    def format_task_list(
        cls,
        tasks: List[Task],
        language: str = "en",
        filter_type: str = ""
    ) -> str:
        """
        Format task list message.

        Args:
            tasks: List of tasks
            language: Response language ('en' or 'ur')
            filter_type: Filter description (e.g., "pending", "completed")

        Returns:
            Formatted message
        """
        templates = cls.TEMPLATES.get(language, cls.TEMPLATES["en"])

        if not tasks:
            return templates["task_list_empty"].format(filter=filter_type + " " if filter_type else "")

        # Format task list
        task_items = []
        for i, task in enumerate(tasks, 1):
            status_icon = "✓" if task.status.value == "completed" else "○"
            task_items.append(f"{i}. {status_icon} {task.title}")

        task_list_str = "\n".join(task_items)

        return templates["task_list"].format(
            count=len(tasks),
            filter=filter_type + " " if filter_type else "",
            list=task_list_str
        )

    @classmethod
    def format_task_not_found(cls, language: str = "en") -> str:
        """Format task not found error."""
        templates = cls.TEMPLATES.get(language, cls.TEMPLATES["en"])
        return templates["task_not_found"]

    @classmethod
    def format_error(cls, suggestion: str = "", language: str = "en") -> str:
        """Format generic error message."""
        templates = cls.TEMPLATES.get(language, cls.TEMPLATES["en"])
        return templates["error"].format(suggestion=suggestion)

    @classmethod
    def format_ambiguous(cls, language: str = "en") -> str:
        """Format ambiguous intent message."""
        templates = cls.TEMPLATES.get(language, cls.TEMPLATES["en"])
        return templates["ambiguous"]

    @classmethod
    def add_rtl_markers(cls, text: str, language: str) -> str:
        """
        Add RTL markers for Urdu text.

        Args:
            text: Text to mark
            language: Language code

        Returns:
            Text with RTL markers if Urdu
        """
        if language == "ur":
            # Add RTL mark (U+200F) at the start
            return f"\u200F{text}"
        return text


# Convenience instance
response_formatter = ResponseFormatter()
