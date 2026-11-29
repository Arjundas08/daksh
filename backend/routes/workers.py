"""
Workers Router for DAKSH 2.0.
Handles registration (text & voice), Argon2/JWT login, profile management,
and Public QR Verification + Dynamic Trust Score Engine.
"""

import json
import re
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Request, UploadFile, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from db import get_db_session
from models import Contract, Job, JobApplication, Worker
from schemas import (
    TokenPair,
    TrustScoreBreakdown,
    WorkerAuthResponse,
    WorkerLogin,
    WorkerPublic,
    WorkerRegister,
    WorkerUpdate,
)
from security import (
    create_access_token,
    create_refresh_token,
    get_current_user,
    get_current_worker,
    hash_password,
    limiter,
    verify_password,
)
from services.gemini_client import get_gemini_model
from services.trust_score import compute_worker_trust_score

router = APIRouter(prefix="/api/workers", tags=["Workers"])

MAX_AUDIO_BYTES = 10 * 1024 * 1024  # 10 MB


def _issue_worker_tokens(worker: Worker) -> TokenPair:
    return TokenPair(
        access_token=create_access_token(worker.id, "worker"),
        refresh_token=create_refresh_token(worker.id, "worker"),
        role="worker",
    )


@router.post("/check-phone")
@limiter.limit("30/minute")
def check_phone(request: Request, req: dict, db: Session = Depends(get_db_session)):
    """Check if a worker phone number or email is already registered."""
    identifier = (req.get("phone") or "").strip()
    if not identifier:
        raise HTTPException(status_code=400, detail="Phone or email is required")

    worker = db.scalar(
        select(Worker).where((Worker.phone == identifier) | (Worker.email == identifier))
    )
    if worker:
        return {"exists": True, "worker": WorkerPublic.model_validate(worker).model_dump()}
    return {"exists": False}


@router.post("/register", response_model=WorkerAuthResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit("10/minute")
def register_worker(
    request: Request,
    req: WorkerRegister,
    db: Session = Depends(get_db_session),
):
    """Register a new worker with Argon2-hashed password and return JWT tokens."""
    existing = db.scalar(select(Worker).where(Worker.phone == req.phone.strip()))
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Phone number already registered",
        )

    worker = Worker(
        name=req.name.strip(),
        email=req.email.strip(),
        phone=req.phone.strip(),
        password_hash=hash_password(req.password) if req.password else "",
        google_uid=req.google_uid.strip(),
        skill=req.skill.strip(),
        location=req.location.strip(),
        experience=req.experience.strip(),
        photo=req.photo,
        is_verified=bool(req.google_uid),
    )

    breakdown = compute_worker_trust_score(worker)
    worker.trust_score = breakdown["total_score"]

    db.add(worker)
    db.commit()
    db.refresh(worker)

    return WorkerAuthResponse(
        worker=WorkerPublic.model_validate(worker),
        tokens=_issue_worker_tokens(worker),
    )


@router.post("/login", response_model=WorkerAuthResponse)
@limiter.limit("15/minute")
def login_worker(
    request: Request,
    req: WorkerLogin,
    db: Session = Depends(get_db_session),
):
    """Authenticate a worker with phone/email and Argon2 password."""
    identifier = req.phone.strip()
    worker = db.scalar(
        select(Worker).where((Worker.phone == identifier) | (Worker.email == identifier))
    )
    if not worker:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")

    if not worker.password_hash or not verify_password(req.password, worker.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    return WorkerAuthResponse(
        worker=WorkerPublic.model_validate(worker),
        tokens=_issue_worker_tokens(worker),
    )


@router.post("/register-voice")
@limiter.limit("10/minute")
async def register_worker_voice(
    request: Request,
    audio: UploadFile = File(...),
    language: str = Form("hi"),
    phone: str = Form(""),
    password: str = Form(""),
    db: Session = Depends(get_db_session),
):
    """Register a worker from a voice recording using Gemini multimodal extraction."""
    audio_bytes = await audio.read()
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Empty audio recording")
    if len(audio_bytes) > MAX_AUDIO_BYTES:
        raise HTTPException(status_code=413, detail="Audio exceeds 10MB limit")

    model = get_gemini_model()
    extracted = {
        "name": "Daksh Worker",
        "skill": "General Helper",
        "location": "India",
        "experience": "1 year",
        "transcript": "",
    }

    if model is not None:
        prompt = (
            "Listen to this construction worker's voice introduction (may be Hindi, Telugu, Marathi, Tamil, or English). "
            "Extract JSON only (no markdown): "
            '{"name": "...", "skill": "<Mason|Electrician|Plumber|Carpenter|Painter|Welder|Tile Fitter|Crane Operator|General Helper>", '
            '"location": "...", "experience": "...", "transcript": "..."}'
        )
        mime_type = audio.content_type or "audio/webm"
        try:
            resp = model.generate_content([prompt, {"mime_type": mime_type, "data": audio_bytes}])
            match = re.search(r"\{.*\}", resp.text, re.DOTALL)
            if match:
                parsed = json.loads(match.group(0))
                extracted.update({k: v for k, v in parsed.items() if v})
        except Exception:
            pass

    phone_val = phone.strip() or f"v-{abs(hash(audio_bytes[:64])) % 10**10}"
    if db.scalar(select(Worker).where(Worker.phone == phone_val)):
        raise HTTPException(status_code=409, detail="Phone number already registered")

    worker = Worker(
        name=extracted["name"][:120],
        phone=phone_val[:32],
        password_hash=hash_password(password) if password else "",
        skill=extracted["skill"][:64],
        location=extracted["location"][:160],
        experience=extracted["experience"][:120],
    )
    worker.trust_score = compute_worker_trust_score(worker)["total_score"]
    db.add(worker)
    db.commit()
    db.refresh(worker)

    return {
        "success": True,
        "transcript": extracted.get("transcript", ""),
        "worker": WorkerPublic.model_validate(worker).model_dump(),
        "tokens": _issue_worker_tokens(worker).model_dump(),
    }


@router.get("")
def list_workers(
    skill: Optional[str] = None,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db_session),
):
    """List registered workers with pagination and optional skill filter."""
    stmt = select(Worker).order_by(Worker.trust_score.desc(), Worker.created_at.desc())
    if skill:
        stmt = stmt.where(Worker.skill.ilike(f"%{skill}%"))
    workers = db.scalars(stmt.offset(offset).limit(limit)).all()
    return {
        "workers": [WorkerPublic.model_validate(w).model_dump() for w in workers],
        "count": len(workers),
        "limit": limit,
        "offset": offset,
    }


@router.get("/{worker_id}")
def get_worker(worker_id: str, db: Session = Depends(get_db_session)):
    """Get a single worker profile (without sensitive fields)."""
    worker = db.get(Worker, worker_id)
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")
    return {"worker": WorkerPublic.model_validate(worker).model_dump()}


@router.patch("/{worker_id}")
def update_worker_profile(
    worker_id: str,
    payload: WorkerUpdate,
    current_worker: Worker = Depends(get_current_worker),
    db: Session = Depends(get_db_session),
):
    """Update authenticated worker's own profile."""
    if current_worker.id != worker_id:
        raise HTTPException(status_code=403, detail="Cannot edit another worker's profile")

    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(current_worker, field, value)

    signed_count = db.scalar(
        select(func.count(Contract.id)).where(
            Contract.worker_id == current_worker.id, Contract.status == "signed"
        )
    ) or 0
    completed_count = db.scalar(
        select(func.count(Contract.id)).where(
            Contract.worker_id == current_worker.id, Contract.status == "completed"
        )
    ) or 0
    current_worker.trust_score = compute_worker_trust_score(
        current_worker, signed_count, completed_count
    )["total_score"]

    db.commit()
    db.refresh(current_worker)
    return {"success": True, "worker": WorkerPublic.model_validate(current_worker).model_dump()}


@router.get("/{worker_id}/trust-score", response_model=TrustScoreBreakdown)
def get_worker_trust_score(worker_id: str, db: Session = Depends(get_db_session)):
    """Return transparent Trust Score breakdown for a worker."""
    worker = db.get(Worker, worker_id)
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")

    signed_count = db.scalar(
        select(func.count(Contract.id)).where(
            Contract.worker_id == worker.id, Contract.status == "signed"
        )
    ) or 0
    completed_count = db.scalar(
        select(func.count(Contract.id)).where(
            Contract.worker_id == worker.id, Contract.status == "completed"
        )
    ) or 0

    breakdown = compute_worker_trust_score(worker, signed_count, completed_count)
    if worker.trust_score != breakdown["total_score"]:
        worker.trust_score = breakdown["total_score"]
        db.commit()
    return breakdown


@router.get("/{worker_id}/verify")
def verify_worker_public(worker_id: str, db: Session = Depends(get_db_session)):
    """
    Public QR Verification Endpoint.
    Returns sanitized worker credentials, Trust Score breakdown, and recent verified job history.
    """
    worker = db.get(Worker, worker_id)
    if not worker:
        raise HTTPException(status_code=404, detail="Worker credential not found")

    signed_count = db.scalar(
        select(func.count(Contract.id)).where(
            Contract.worker_id == worker.id, Contract.status == "signed"
        )
    ) or 0
    completed_contracts = db.execute(
        select(Contract, Job)
        .join(Job, Contract.job_id == Job.id)
        .where(Contract.worker_id == worker.id, Contract.status == "completed")
        .order_by(Contract.completed_at.desc())
        .limit(5)
    ).all()

    breakdown = compute_worker_trust_score(worker, signed_count, len(completed_contracts))
    if worker.trust_score != breakdown["total_score"]:
        worker.trust_score = breakdown["total_score"]
        db.commit()

    return {
        "verified": True,
        "credential_id": worker.id,
        "worker": {
            "id": worker.id,
            "name": worker.name,
            "skill": worker.skill,
            "location": worker.location,
            "experience": worker.experience,
            "photo": worker.photo,
            "jobs_completed": worker.jobs_completed,
            "is_verified": worker.is_verified or bool(worker.google_uid),
            "member_since": worker.created_at,
        },
        "trust_score": breakdown,
        "recent_completed_jobs": [
            {
                "job_title": job.title,
                "contractor_name": job.contractor_name,
                "location": job.location,
                "amount": contract.total_amount,
                "completed_at": contract.completed_at,
            }
            for contract, job in completed_contracts
        ],
    }
