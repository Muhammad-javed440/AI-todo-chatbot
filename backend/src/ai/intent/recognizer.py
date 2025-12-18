"""
Intent recognition using AI (Anthropic Claude or Gemini).
Classifies user messages into task management intents.
"""
from typing import Dict, Any, List, Optional
from enum import Enum
import logging
import json

from src.integrations.gemini_client import gemini_service
from src.integrations.anthropic_client import anthropic_service
from src.ai.prompts import get_intent_prompt
from src.config import settings

logger = logging.getLogger(__name__)


class Intent(str, Enum):
    """Task management intent categories."""
    CREATE_TASK = "CREATE_TASK"
    LIST_TASKS = "LIST_TASKS"
    UPDATE_TASK = "UPDATE_TASK"
    DELETE_TASK = "DELETE_TASK"
    COMPLETE_TASK = "COMPLETE_TASK"
    AMBIGUOUS = "AMBIGUOUS"


class IntentRecognizer:
    """Recognizes user intents using configured AI provider (Anthropic Claude or Gemini)."""

    def __init__(self):
        """Initialize the intent recognizer."""
        self.system_prompt = get_intent_prompt()
        self.ai_service = self._get_ai_service()
        logger.info(f"IntentRecognizer initialized with provider: {settings.ai_provider}")

    def _get_ai_service(self):
        """Get the configured AI service."""
        if settings.ai_provider == "anthropic":
            return anthropic_service
        else:
            return gemini_service

    async def recognize(
        self,
        user_message: str,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Recognize intent from user message.

        Args:
            user_message: User's natural language command
            conversation_history: Optional recent conversation context

        Returns:
            Dict with:
                - intent: Intent category
                - confidence: Confidence score (0-1)
                - entities: Extracted entities (title, priority, etc.)
                - language: Detected language ('en' or 'ur')

        Example:
            >>> result = await recognizer.recognize("Add task: buy groceries")
            >>> result["intent"]  # "CREATE_TASK"
            >>> result["entities"]["title"]  # "buy groceries"
        """
        try:
            # Build messages for AI
            messages = self._build_messages(user_message, conversation_history)

            # Call configured AI service
            response = await self.ai_service.chat_completion(
                messages=messages,
                temperature=0.3,  # Lower temperature for more consistent classification
                max_tokens=500
            )

            # Parse response
            result = self._parse_response(response, user_message)

            logger.info(
                f"Intent recognized: {result['intent']} "
                f"(confidence: {result['confidence']:.2f}, language: {result['language']})"
            )

            return result

        except Exception as e:
            logger.error(f"Intent recognition error: {e}")
            return {
                "intent": Intent.AMBIGUOUS,
                "confidence": 0.0,
                "entities": {},
                "language": "en",
                "error": str(e)
            }

    def _build_messages(
        self,
        user_message: str,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> List[Dict[str, str]]:
        """Build message list for Gemini API."""
        messages = [
            {
                "role": "system",
                "content": self.system_prompt + "\n\n" + self._get_output_format_instruction()
            }
        ]

        # Add conversation history if provided
        if conversation_history:
            messages.extend(conversation_history[-6:])  # Last 3 turns

        # Add current user message
        messages.append({
            "role": "user",
            "content": f"Classify this command and extract entities:\n\n{user_message}"
        })

        return messages

    def _get_output_format_instruction(self) -> str:
        """Get instructions for structured output format."""
        return """
IMPORTANT: Respond ONLY with valid JSON in this exact format:

{
  "intent": "CREATE_TASK|LIST_TASKS|UPDATE_TASK|DELETE_TASK|COMPLETE_TASK|AMBIGUOUS",
  "confidence": 0.0-1.0,
  "language": "en|ur",
  "entities": {
    "title": "task title if CREATE_TASK",
    "task_reference": "reference if UPDATE/DELETE/COMPLETE",
    "priority": "high|medium|low if mentioned",
    "tags": ["tag1", "tag2"] if mentioned,
    "due_date_text": "natural language date if mentioned",
    "filter": "status|priority|tags if LIST_TASKS"
  }
}

Do not include any text before or after the JSON.
"""

    def _parse_response(self, response: Dict[str, Any], user_message: str) -> Dict[str, Any]:
        """Parse Gemini response into structured result."""
        try:
            # Extract content from response
            content = response["choices"][0]["message"]["content"]

            # Try to parse as JSON
            try:
                result = json.loads(content.strip())

                # Validate and normalize
                result["intent"] = Intent(result.get("intent", Intent.AMBIGUOUS))
                result["confidence"] = float(result.get("confidence", 0.5))
                result["language"] = result.get("language", self._detect_language_fallback(user_message))
                result["entities"] = result.get("entities", {})

                return result

            except json.JSONDecodeError:
                logger.warning(f"Failed to parse JSON response: {content}")
                return self._create_fallback_result(user_message)

        except Exception as e:
            logger.error(f"Error parsing response: {e}")
            return self._create_fallback_result(user_message)

    def _detect_language_fallback(self, text: str) -> str:
        """Fallback language detection (simple heuristic)."""
        # Check for Urdu Unicode range (0600-06FF)
        urdu_chars = sum(1 for char in text if '\u0600' <= char <= '\u06FF')
        total_chars = len([c for c in text if c.isalpha()])

        if total_chars == 0:
            return "en"

        # If more than 30% Urdu characters, consider it Urdu
        return "ur" if (urdu_chars / total_chars) > 0.3 else "en"

    def _create_fallback_result(self, user_message: str) -> Dict[str, Any]:
        """Create a fallback result when parsing fails."""
        return {
            "intent": Intent.AMBIGUOUS,
            "confidence": 0.3,
            "language": self._detect_language_fallback(user_message),
            "entities": {},
            "error": "Failed to parse AI response"
        }


# Singleton instance
intent_recognizer = IntentRecognizer()
