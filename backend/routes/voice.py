"""
Async Voice Router for DAKSH 2.0.
Handles voice transcription (ASR), synthesis (TTS), translation, and status check.
"""

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import Response
from pydantic import BaseModel, Field

from security import limiter
from services.bhashini import (
    LANG_CODES,
    get_language_name,
    is_bhashini_configured,
    speech_to_text,
    text_to_speech,
    translate_text,
)

router = APIRouter(prefix="/api/voice", tags=["Voice"])

MAX_AUDIO_BYTES = 10 * 1024 * 1024  # 10 MB


class SynthesizeRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=2000)
    language: str = "hi"
    gender: str = "female"


class TranslateRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=2000)
    source_lang: str
    target_lang: str


@router.post("/transcribe")
@limiter.limit("20/minute")
async def transcribe_audio(
    request: Request,
    audio: UploadFile = File(...),
    language: str = Form("hi"),
):
    """Transcribe an audio file using async Bhashini ASR."""
    audio_bytes = await audio.read()
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Empty audio file")
    if len(audio_bytes) > MAX_AUDIO_BYTES:
        raise HTTPException(status_code=413, detail="Audio file exceeds 10MB limit")

    text, detected_lang = await speech_to_text(audio_bytes, language)

    if not text or text.startswith("ASR error:"):
        raise HTTPException(status_code=502, detail="Voice transcription service unavailable")

    return {
        "success": True,
        "text": text,
        "detected_language": detected_lang,
        "language_name": get_language_name(detected_lang),
    }


@router.post("/synthesize")
@limiter.limit("30/minute")
async def synthesize_speech(request: Request, req: SynthesizeRequest):
    """Synthesize text to audio via async Bhashini TTS."""
    audio_bytes = await text_to_speech(req.text, req.language, req.gender)
    if not audio_bytes:
        raise HTTPException(status_code=502, detail="Speech synthesis unavailable")
    return Response(content=audio_bytes, media_type="audio/wav")


@router.post("/translate")
@limiter.limit("30/minute")
async def translate(request: Request, req: TranslateRequest):
    """Translate text between supported Indian languages."""
    translated = await translate_text(req.text, req.source_lang, req.target_lang)
    return {
        "success": True,
        "translated_text": translated,
        "source_lang": req.source_lang,
        "target_lang": req.target_lang,
    }


@router.get("/status")
async def voice_status():
    """Check Bhashini configuration status."""
    return {
        "bhashini_configured": is_bhashini_configured(),
        "supported_languages": LANG_CODES,
    }
