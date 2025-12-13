"""
OpenAI API client wrapper for Whisper (STT) and TTS services.
Chat completions are handled by Gemini - see gemini_client.py
Provides centralized configuration and error handling.
"""
from openai import OpenAI, AsyncOpenAI
from typing import List, Dict, Any, Optional
import logging

from src.config import settings

logger = logging.getLogger(__name__)

# Initialize OpenAI clients
client = OpenAI(api_key=settings.openai_api_key)
async_client = AsyncOpenAI(api_key=settings.openai_api_key)


class OpenAIService:
    """
    Wrapper service for OpenAI API operations.
    Provides methods for STT (Whisper) and TTS only.
    Note: Chat completions are now handled by GeminiService.
    """

    @staticmethod
    async def transcribe_audio(
        audio_file: bytes,
        language: Optional[str] = None,
        model: str = "whisper-1"
    ) -> str:
        """
        Transcribe audio to text using Whisper.

        Args:
            audio_file: Audio file bytes
            language: Optional language code (e.g., "en", "ur")
            model: Whisper model (default: whisper-1)

        Returns:
            Transcribed text

        Example:
            >>> with open("audio.mp3", "rb") as f:
            ...     text = await OpenAIService.transcribe_audio(f.read(), language="en")
        """
        try:
            request_params = {
                "model": model,
                "file": audio_file,
            }

            if language:
                request_params["language"] = language

            response = await async_client.audio.transcriptions.create(**request_params)

            logger.info(f"Audio transcription successful: length={len(response.text)} chars")

            return response.text

        except Exception as e:
            logger.error(f"OpenAI transcription error: {e}")
            raise

    @staticmethod
    async def synthesize_speech(
        text: str,
        voice: str = "alloy",
        model: str = "tts-1",
        response_format: str = "mp3"
    ) -> bytes:
        """
        Synthesize speech from text using TTS.

        Args:
            text: Text to synthesize
            voice: Voice to use (alloy, echo, fable, onyx, nova, shimmer)
            model: TTS model (tts-1 or tts-1-hd)
            response_format: Audio format (mp3, opus, aac, flac)

        Returns:
            Audio bytes

        Example:
            >>> audio = await OpenAIService.synthesize_speech("Task created successfully")
        """
        try:
            response = await async_client.audio.speech.create(
                model=model,
                voice=voice,
                input=text,
                response_format=response_format
            )

            audio_bytes = response.content

            logger.info(
                f"Speech synthesis successful: "
                f"text_length={len(text)}, audio_size={len(audio_bytes)} bytes"
            )

            return audio_bytes

        except Exception as e:
            logger.error(f"OpenAI TTS error: {e}")
            raise


# Export singleton instance
openai_service = OpenAIService()
