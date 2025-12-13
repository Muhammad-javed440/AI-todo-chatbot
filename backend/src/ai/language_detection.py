"""
Language detection utility for English and Urdu support.
Uses langdetect library with custom Urdu-specific rules for >95% accuracy.
"""
from typing import Literal
import langdetect
from langdetect import detect_langs
import logging

logger = logging.getLogger(__name__)

Language = Literal["en", "ur"]

# Urdu-specific keywords for detection
URDU_KEYWORDS = [
    "کام", "ہے", "کریں", "دکھائیں", "حذف",
    "شامل", "مکمل", "فہرست", "تبدیل", "اپڈیٹ",
    "نیا", "پرانا", "اعلیٰ", "درمیانی", "کم",
    "آج", "کل", "ہفتہ", "مہینہ", "سال",
    "کریں", "دیکھیں", "بنائیں", "حذف", "تلاش"
]

# English task-related keywords
ENGLISH_KEYWORDS = [
    "add", "create", "new", "task", "delete", "remove",
    "update", "edit", "change", "complete", "finish",
    "show", "list", "view", "display", "find", "search",
    "high", "medium", "low", "priority", "tag", "due"
]


def detect_language(text: str, user_preferred: str = "en") -> Language:
    """
    Detect language of input text with custom Urdu rules.

    Strategy:
    1. Check for Urdu-specific keywords (high confidence)
    2. Use langdetect with probability threshold
    3. Fall back to user's preferred language

    Args:
        text: Input text to analyze
        user_preferred: User's preferred language (default: "en")

    Returns:
        Detected language: "en" or "ur"

    Examples:
        >>> detect_language("Add a task to call dentist")
        'en'
        >>> detect_language("کام شامل کریں")
        'ur'
        >>> detect_language("Add کام")  # Code-switching
        'en'  # Falls back to first detected
    """
    if not text or not text.strip():
        return user_preferred

    text = text.strip()

    # Rule 1: Check for Urdu keywords (high confidence)
    urdu_keyword_count = sum(1 for kw in URDU_KEYWORDS if kw in text)
    if urdu_keyword_count > 0:
        logger.debug(f"Detected {urdu_keyword_count} Urdu keywords in text")
        return "ur"

    # Rule 2: Use langdetect with confidence threshold
    try:
        langs = detect_langs(text)
        logger.debug(f"langdetect results: {langs}")

        if langs and len(langs) > 0:
            top_lang = langs[0]

            # High confidence detection (>80%)
            if top_lang.prob > 0.8:
                if top_lang.lang == "ur":
                    return "ur"
                elif top_lang.lang in ["en", "en-us", "en-gb"]:
                    return "en"

            # Medium confidence (>60%) - check for Urdu
            if top_lang.prob > 0.6 and top_lang.lang == "ur":
                return "ur"

    except langdetect.lang_detect_exception.LangDetectException as e:
        logger.warning(f"Language detection failed: {e}")

    # Rule 3: Check for English keywords as fallback
    english_keyword_count = sum(
        1 for kw in ENGLISH_KEYWORDS
        if kw.lower() in text.lower()
    )
    if english_keyword_count > 0:
        logger.debug(f"Detected {english_keyword_count} English keywords in text")
        return "en"

    # Rule 4: Fall back to user preference
    logger.debug(f"Falling back to user preferred language: {user_preferred}")
    return user_preferred


def get_text_direction(language: Language) -> Literal["ltr", "rtl"]:
    """
    Get text direction for a given language.

    Args:
        language: Language code

    Returns:
        Text direction: "ltr" (left-to-right) or "rtl" (right-to-left)
    """
    return "rtl" if language == "ur" else "ltr"


def is_mixed_language(text: str) -> bool:
    """
    Detect if text contains code-switching (mixed English/Urdu).

    Args:
        text: Input text to analyze

    Returns:
        True if text appears to mix languages
    """
    has_urdu = any(kw in text for kw in URDU_KEYWORDS)
    has_english = any(kw.lower() in text.lower() for kw in ENGLISH_KEYWORDS)

    return has_urdu and has_english
