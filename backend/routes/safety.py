"""
Safety Audit Router for DAKSH 2.0.
Validates image uploads, stores them via storage service, runs Gemini Vision analysis,
and persists reports to PostgreSQL/SQLite.
"""

import json
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Request, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from db import get_db_session
from models import SafetyReport
from security import get_current_user, limiter
from services.gemini_vision import analyze_safety_image
from services.storage import ALLOWED_IMAGE_TYPES, upload_image

router = APIRouter(prefix="/api/safety", tags=["Safety"])


@router.post("/analyze")
@limiter.limit("10/minute")
async def analyze_site_safety(
    request: Request,
    image: UploadFile = File(...),
    contractor_id: str = Form("default-contractor"),
    _auth=Depends(get_current_user),
    db: Session = Depends(get_db_session),
):
    """Upload a site photo and run AI safety hazard & PPE analysis."""
    content_type = (image.content_type or "image/jpeg").lower()
    if content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=400, detail="Unsupported image format. Allowed: JPEG, PNG, WebP.")

    image_url = await upload_image(image, folder="daksh/safety")
    await image.seek(0)
    image_bytes = await image.read()

    analysis = analyze_safety_image(image_bytes, mime_type=content_type)

    report = SafetyReport(
        contractor_id=_auth["id"] if _auth["role"] == "contractor" else contractor_id,
        safety_score=analysis["safety_score"],
        hazards=json.dumps(analysis["hazards"]),
        recommendations=json.dumps(analysis["recommendations"]),
        image_url=image_url,
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    return {
        "success": True,
        "report": {
            "id": report.id,
            "contractor_id": report.contractor_id,
            "safety_score": report.safety_score,
            "hazards": analysis["hazards"],
            "recommendations": analysis["recommendations"],
            "ppe_status": analysis.get("ppe_status", {}),
            "summary": analysis.get("summary", ""),
            "image_url": report.image_url,
            "created_at": report.created_at,
        },
    }


@router.get("/reports")
def list_safety_reports(
    contractor_id: str | None = None,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db_session),
):
    """List safety reports with pagination."""
    stmt = select(SafetyReport).order_by(SafetyReport.created_at.desc())
    if contractor_id:
        stmt = stmt.where(SafetyReport.contractor_id == contractor_id)
    reports = db.scalars(stmt.offset(offset).limit(limit)).all()

    return {
        "reports": [
            {
                "id": r.id,
                "contractor_id": r.contractor_id,
                "safety_score": r.safety_score,
                "hazards": json.loads(r.hazards or "[]"),
                "recommendations": json.loads(r.recommendations or "[]"),
                "image_url": r.image_url,
                "created_at": r.created_at,
            }
            for r in reports
        ]
    }
