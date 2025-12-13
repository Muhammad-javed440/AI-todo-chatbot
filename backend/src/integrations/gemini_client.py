"""
Google Gemini API client using OpenAI SDK with Gemini's OpenAI-compatible endpoint.
Provides the same interface as OpenAI for seamless integration.
"""
from openai import AsyncOpenAI
from typing import List, Dict, Any, Optional
import logging

from src.config import settings

logger = logging.getLogger(__name__)

# Initialize Gemini client using OpenAI SDK with Gemini endpoint
gemini_client = AsyncOpenAI(
    api_key=settings.gemini_api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)


class GeminiService:
    """
    Wrapper service for Google Gemini API using OpenAI-compatible interface.
    Uses the OpenAI SDK pointed at Gemini's endpoint for seamless integration.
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
        Create a chat completion with Gemini using OpenAI-compatible interface.

        Args:
            messages: List of message dicts with 'role' and 'content'
            model: Model to use (defaults to settings.gemini_model)
            functions: Optional function schemas for function calling
            temperature: Sampling temperature (0-2)
            max_tokens: Maximum tokens in response
            timeout: Request timeout in seconds

        Returns:
            API response dict (OpenAI-compatible format)

        Example:
            >>> messages = [
            ...     {"role": "system", "content": "You are a helpful assistant"},
            ...     {"role": "user", "content": "Add task: call dentist"}
            ... ]
            >>> response = await GeminiService.chat_completion(messages)
        """
        try:
            # Use configured model if not specified
            if model is None:
                model = settings.gemini_model

            request_params = {
                "model": model,
                "messages": messages,
                "temperature": temperature,
            }

            # Add optional parameters
            if functions:
                request_params["functions"] = functions
                request_params["function_call"] = "auto"

            if max_tokens:
                request_params["max_tokens"] = max_tokens

            if timeout:
                request_params["timeout"] = timeout

            # Call Gemini using OpenAI SDK
            response = await gemini_client.chat.completions.create(**request_params)

            logger.info(
                f"Gemini chat completion successful: model={model}, "
                f"tokens={response.usage.total_tokens if response.usage else 'unknown'}"
            )

            return response.model_dump()

        except Exception as e:
            logger.error(f"Gemini chat completion error: {e}")
            raise


# Export singleton instance
gemini_service = GeminiService()
