"""
Centralized Gemini AI Client for DAKSH 2.0.
Lazy initialization so missing API keys don't crash module imports.
"""

from functools import lru_cache
from typing import Optional
import google.generativeai as genai
from config import get_settings


@lru_cache
def _configure_gemini() -> bool:
    settings = get_settings()
    if not settings.GEMINI_API_KEY:
        return False
    genai.configure(api_key=settings.GEMINI_API_KEY)
    return True


def get_gemini_model(model_name: Optional[str] = None):
    """Return a configured GenerativeModel or None if GEMINI_API_KEY is not set."""
    if not _configure_gemini():
        return None
    settings = get_settings()
    return genai.GenerativeModel(model_name or settings.GEMINI_TEXT_MODEL)


def get_vision_model():
    """Return a configured Gemini Vision model or None if GEMINI_API_KEY is not set."""
    settings = get_settings()
    return get_gemini_model(settings.GEMINI_VISION_MODEL)
