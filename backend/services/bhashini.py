"""
Async Bhashini Voice & Translation Service for DAKSH 2.0.
Uses httpx.AsyncClient (non-blocking) with pipeline config caching.
"""

import base64
import re
from typing import Dict, Optional, Tuple

import httpx

from config import get_settings

PIPELINE_CONFIG_URL = "https://meity-auth.ulcacontrib.org/ulca/apis/v0/model/getModelsPipeline"
INFERENCE_URL = "https://dhruva-api.bhashini.gov.in/services/inference/pipeline"

LANG_CODES = {
    "Hindi": "hi",
    "Telugu": "te",
    "Tamil": "ta",
    "Kannada": "kn",
    "English": "en",
    "Bengali": "bn",
    "Marathi": "mr",
    "Gujarati": "gu",
    "Malayalam": "ml",
    "Auto-Detect": "auto",
}

CODE_TO_LANG = {v: k for k, v in LANG_CODES.items()}

UNICODE_LANG_MAP = [
    (r"[\u0C00-\u0C7F]", "te"),  # Telugu
    (r"[\u0B80-\u0BFF]", "ta"),  # Tamil
    (r"[\u0C80-\u0CFF]", "kn"),  # Kannada
    (r"[\u0980-\u09FF]", "bn"),  # Bengali
    (r"[\u0A80-\u0AFF]", "gu"),  # Gujarati
    (r"[\u0D00-\u0D7F]", "ml"),  # Malayalam
    (r"[\u0933\u0934]", "mr"),   # Marathi-specific Devanagari (ळ, ऴ)
    (r"[\u0900-\u097F]", "hi"),  # Devanagari -> Hindi
]

# Simple in-memory cache for Bhashini pipeline configs
_pipeline_cache: Dict[str, dict] = {}


def is_bhashini_configured() -> bool:
    settings = get_settings()
    return bool(settings.BHASHINI_USER_ID and settings.BHASHINI_API_KEY)


def get_language_name(code: str) -> str:
    return CODE_TO_LANG.get(code, code)


def detect_language(text: str) -> str:
    for pattern, lang in UNICODE_LANG_MAP:
        if re.search(pattern, text):
            return lang
    return "en"


async def _get_pipeline_config(
    client: httpx.AsyncClient,
    task_type: str,
    source_lang: str,
    target_lang: Optional[str] = None,
) -> Optional[dict]:
    settings = get_settings()
    cache_key = f"{task_type}:{source_lang}:{target_lang or ''}"
    if cache_key in _pipeline_cache:
        return _pipeline_cache[cache_key]

    lang_cfg = {"sourceLanguage": source_lang}
    if target_lang:
        lang_cfg["targetLanguage"] = target_lang

    payload = {
        "pipelineTasks": [{"taskType": task_type, "config": {"language": lang_cfg}}],
        "pipelineRequestConfig": {"pipelineId": settings.BHASHINI_PIPELINE_ID},
    }
    headers = {
        "userID": settings.BHASHINI_USER_ID,
        "ulcaApiKey": settings.BHASHINI_API_KEY,
        "Content-Type": "application/json",
    }

    resp = await client.post(PIPELINE_CONFIG_URL, json=payload, headers=headers)
    if resp.status_code != 200:
        return None
    data = resp.json()
    _pipeline_cache[cache_key] = data
    return data


async def speech_to_text(audio_bytes: bytes, language: str = "hi") -> Tuple[str, str]:
    """Transcribe audio bytes using Bhashini ASR."""
    if not is_bhashini_configured():
        return "ASR error: Bhashini credentials not configured", language

    lang_code = LANG_CODES.get(language, language)
    if lang_code == "auto":
        lang_code = "hi"

    audio_b64 = base64.b64encode(audio_bytes).decode("utf-8")

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            cfg = await _get_pipeline_config(client, "asr", lang_code)
            if not cfg:
                return "ASR error: Could not fetch Bhashini pipeline config", lang_code

            service_id = cfg["pipelineResponseConfig"][0]["config"][0]["serviceId"]
            auth_key = cfg["pipelineInferenceAPIEndPoint"]["inferenceApiKey"]["value"]
            auth_name = cfg["pipelineInferenceAPIEndPoint"]["inferenceApiKey"]["name"]
            endpoint = cfg["pipelineInferenceAPIEndPoint"].get("callbackUrl", INFERENCE_URL)

            payload = {
                "pipelineTasks": [
                    {
                        "taskType": "asr",
                        "config": {
                            "language": {"sourceLanguage": lang_code},
                            "serviceId": service_id,
                            "audioFormat": "wav",
                            "samplingRate": 16000,
                        },
                    }
                ],
                "inputData": {"audio": [{"audioContent": audio_b64}]},
            }
            resp = await client.post(
                endpoint,
                json=payload,
                headers={auth_name: auth_key, "Content-Type": "application/json"},
            )
            if resp.status_code != 200:
                return f"ASR error: HTTP {resp.status_code}", lang_code

            output = resp.json()["pipelineResponse"][0]["output"][0]["source"]
            return output, lang_code
    except Exception as exc:
        return f"ASR error: {type(exc).__name__}", lang_code


async def translate_text(text: str, source_lang: str, target_lang: str) -> str:
    """Translate text between Indian languages via Bhashini NMT."""
    if not text or source_lang == target_lang or not is_bhashini_configured():
        return text

    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            cfg = await _get_pipeline_config(client, "translation", source_lang, target_lang)
            if not cfg:
                return text

            service_id = cfg["pipelineResponseConfig"][0]["config"][0]["serviceId"]
            auth_key = cfg["pipelineInferenceAPIEndPoint"]["inferenceApiKey"]["value"]
            auth_name = cfg["pipelineInferenceAPIEndPoint"]["inferenceApiKey"]["name"]
            endpoint = cfg["pipelineInferenceAPIEndPoint"].get("callbackUrl", INFERENCE_URL)

            payload = {
                "pipelineTasks": [
                    {
                        "taskType": "translation",
                        "config": {
                            "language": {"sourceLanguage": source_lang, "targetLanguage": target_lang},
                            "serviceId": service_id,
                        },
                    }
                ],
                "inputData": {"input": [{"source": text}]},
            }
            resp = await client.post(
                endpoint,
                json=payload,
                headers={auth_name: auth_key, "Content-Type": "application/json"},
            )
            if resp.status_code != 200:
                return text
            return resp.json()["pipelineResponse"][0]["output"][0]["target"]
    except Exception:
        return text


async def text_to_speech(text: str, language: str = "hi", gender: str = "female") -> Optional[bytes]:
    """Synthesize speech audio bytes via Bhashini TTS."""
    if not text or not is_bhashini_configured():
        return None

    lang_code = LANG_CODES.get(language, language)
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            cfg = await _get_pipeline_config(client, "tts", lang_code)
            if not cfg:
                return None

            service_id = cfg["pipelineResponseConfig"][0]["config"][0]["serviceId"]
            auth_key = cfg["pipelineInferenceAPIEndPoint"]["inferenceApiKey"]["value"]
            auth_name = cfg["pipelineInferenceAPIEndPoint"]["inferenceApiKey"]["name"]
            endpoint = cfg["pipelineInferenceAPIEndPoint"].get("callbackUrl", INFERENCE_URL)

            payload = {
                "pipelineTasks": [
                    {
                        "taskType": "tts",
                        "config": {
                            "language": {"sourceLanguage": lang_code},
                            "serviceId": service_id,
                            "gender": gender,
                            "samplingRate": 16000,
                        },
                    }
                ],
                "inputData": {"input": [{"source": text}]},
            }
            resp = await client.post(
                endpoint,
                json=payload,
                headers={auth_name: auth_key, "Content-Type": "application/json"},
            )
            if resp.status_code != 200:
                return None
            audio_b64 = resp.json()["pipelineResponse"][0]["audio"][0]["audioContent"]
            return base64.b64decode(audio_b64)
    except Exception:
        return None
