"""
Gemini Vision Safety Analysis Service for DAKSH 2.0.
Analyzes construction site photos for PPE compliance and safety hazards.
"""

import json
import re
from typing import Any, Dict

from services.gemini_client import get_vision_model

SAFETY_PROMPT = """
You are an expert Construction Site Safety Inspector (OSHA / Indian Construction Safety standards).
Analyze this construction site photo and respond ONLY with a valid JSON object (no markdown, no backticks):
{
  "safety_score": <integer 0-100>,
  "hazards": [<list of specific safety hazards observed, max 5>],
  "recommendations": [<list of actionable safety fixes, max 5>],
  "ppe_status": {
    "helmets": "<present|missing|partial|not_applicable>",
    "vests": "<present|missing|partial|not_applicable>",
    "footwear": "<present|missing|partial|not_applicable>"
  },
  "summary": "<one concise sentence summarizing site safety>"
}
"""


def _extract_json(raw_text: str) -> Dict[str, Any]:
    """Robustly extract JSON from Gemini response text."""
    text = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if fence_match:
        text = fence_match.group(1)
    else:
        brace_match = re.search(r"\{.*\}", text, re.DOTALL)
        if brace_match:
            text = brace_match.group(0)
    return json.loads(text)


def analyze_safety_image(image_bytes: bytes, mime_type: str = "image/jpeg") -> Dict[str, Any]:
    """Analyze a construction site photo using Gemini Vision."""
    model = get_vision_model()
    if model is None:
        return {
            "safety_score": 65,
            "hazards": ["AI Vision key not configured — manual inspection recommended"],
            "recommendations": ["Configure GEMINI_API_KEY for automated PPE & hazard detection"],
            "ppe_status": {"helmets": "not_applicable", "vests": "not_applicable", "footwear": "not_applicable"},
            "summary": "Fallback safety report (Gemini API key missing).",
        }

    try:
        response = model.generate_content([
            SAFETY_PROMPT,
            {"mime_type": mime_type, "data": image_bytes},
        ])
        parsed = _extract_json(response.text)
        score = max(0, min(100, int(parsed.get("safety_score", 50))))
        return {
            "safety_score": score,
            "hazards": parsed.get("hazards", [])[:5],
            "recommendations": parsed.get("recommendations", [])[:5],
            "ppe_status": parsed.get("ppe_status", {}),
            "summary": parsed.get("summary", "Site safety inspection completed."),
        }
    except Exception as exc:
        return {
            "safety_score": 50,
            "hazards": [f"Automated parsing fallback: {type(exc).__name__}"],
            "recommendations": ["Ensure clear lighting and retry site photo capture"],
            "ppe_status": {},
            "summary": "Partial safety audit completed with fallback.",
        }
