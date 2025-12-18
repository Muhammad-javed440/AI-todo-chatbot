"""
Anthropic Claude API client for chat completions.
Provides interface compatible with the application's AI service layer.
"""
from anthropic import AsyncAnthropic
from typing import List, Dict, Any, Optional
import logging

from src.config import settings

logger = logging.getLogger(__name__)

# Initialize Anthropic client
anthropic_client = AsyncAnthropic(
    api_key=settings.anthropic_api_key
)


class AnthropicService:
    """
    Wrapper service for Anthropic Claude API.
    Provides chat completion interface compatible with the application.
    """

    @staticmethod
    async def chat_completion(
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        functions: Optional[List[Dict[str, Any]]] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        timeout: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Create a chat completion with Claude.

        Args:
            messages: List of message dicts with 'role' and 'content'
            model: Model to use (defaults to settings.anthropic_model)
            functions: Optional function schemas (not used by Claude yet)
            temperature: Sampling temperature (0-1 for Claude)
            max_tokens: Maximum tokens in response
            timeout: Request timeout in seconds

        Returns:
            Response dict in OpenAI-compatible format

        Example:
            >>> messages = [
            ...     {"role": "system", "content": "You are a helpful assistant"},
            ...     {"role": "user", "content": "Add task: call dentist"}
            ... ]
            >>> response = await AnthropicService.chat_completion(messages)
        """
        try:
            # Use configured model if not specified
            if model is None:
                model = settings.anthropic_model

            # Separate system message from conversation (Claude requires this)
            system_message = None
            conversation_messages = []

            for msg in messages:
                if msg["role"] == "system":
                    system_message = msg["content"]
                else:
                    conversation_messages.append({
                        "role": msg["role"],
                        "content": msg["content"]
                    })

            request_params = {
                "model": model,
                "messages": conversation_messages,
                "temperature": temperature,
                "max_tokens": max_tokens or 1024,
            }

            # Add system message if present
            if system_message:
                request_params["system"] = system_message

            if timeout:
                request_params["timeout"] = timeout

            # Call Claude API
            response = await anthropic_client.messages.create(**request_params)

            logger.info(
                f"Claude chat completion successful: model={model}, "
                f"input_tokens={response.usage.input_tokens}, "
                f"output_tokens={response.usage.output_tokens}"
            )

            # Convert to OpenAI-compatible format
            return {
                "id": response.id,
                "model": response.model,
                "choices": [
                    {
                        "index": 0,
                        "message": {
                            "role": "assistant",
                            "content": response.content[0].text if response.content else ""
                        },
                        "finish_reason": response.stop_reason
                    }
                ],
                "usage": {
                    "prompt_tokens": response.usage.input_tokens,
                    "completion_tokens": response.usage.output_tokens,
                    "total_tokens": response.usage.input_tokens + response.usage.output_tokens
                }
            }

        except Exception as e:
            logger.error(f"Claude chat completion error: {e}")
            raise


# Export singleton instance
anthropic_service = AnthropicService()
