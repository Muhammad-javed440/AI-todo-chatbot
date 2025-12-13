"""
System prompts loader for AI models.
Loads prompt templates from the specs directory.
"""
from pathlib import Path
from typing import Dict
import logging

logger = logging.getLogger(__name__)

# Base path for system prompts
PROMPTS_DIR = Path(__file__).parent.parent.parent.parent / "specs" / "001-ai-todo-chatbot" / "system-prompts"


class PromptLoader:
    """Loads and caches system prompts from markdown files."""

    _cache: Dict[str, str] = {}

    @classmethod
    def load_prompt(cls, prompt_name: str) -> str:
        """
        Load a system prompt by name.

        Args:
            prompt_name: Name of the prompt file (without .md extension)

        Returns:
            Prompt content as string

        Raises:
            FileNotFoundError: If prompt file doesn't exist
        """
        if prompt_name in cls._cache:
            return cls._cache[prompt_name]

        prompt_path = PROMPTS_DIR / f"{prompt_name}.md"

        if not prompt_path.exists():
            logger.error(f"Prompt file not found: {prompt_path}")
            raise FileNotFoundError(f"System prompt '{prompt_name}' not found")

        try:
            with open(prompt_path, "r", encoding="utf-8") as f:
                content = f.read()

            cls._cache[prompt_name] = content
            logger.info(f"Loaded system prompt: {prompt_name}")
            return content

        except Exception as e:
            logger.error(f"Error loading prompt '{prompt_name}': {e}")
            raise

    @classmethod
    def get_intent_recognition_prompt(cls) -> str:
        """Get the intent recognition system prompt."""
        return cls.load_prompt("intent-recognition")

    @classmethod
    def get_response_formatting_prompt(cls) -> str:
        """Get the response formatting system prompt."""
        return cls.load_prompt("response-formatting")

    @classmethod
    def get_disambiguation_prompt(cls) -> str:
        """Get the disambiguation system prompt."""
        return cls.load_prompt("disambiguation")

    @classmethod
    def clear_cache(cls) -> None:
        """Clear the prompt cache (useful for testing)."""
        cls._cache.clear()


# Convenience functions
def get_intent_prompt() -> str:
    """Get intent recognition prompt."""
    return PromptLoader.get_intent_recognition_prompt()


def get_response_prompt() -> str:
    """Get response formatting prompt."""
    return PromptLoader.get_response_formatting_prompt()


def get_disambiguation_prompt() -> str:
    """Get disambiguation prompt."""
    return PromptLoader.get_disambiguation_prompt()
