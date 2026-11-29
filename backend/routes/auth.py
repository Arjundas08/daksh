"""
Unified Authentication Routes for DAKSH 2.0.
Handles token refresh, Google OAuth sign-in/auto-registration, and /me profile lookup.
"""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from db import get_db_session
from models import Contractor, Worker
from schemas import (
    ContractorPublic,
    GoogleOAuthRequest,
    RefreshTokenRequest,
    TokenPair,
    WorkerPublic,
)
from security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    get_current_user,
    limiter,
)

router = APIRouter(prefix="/api/auth", tags=["Auth"])


@router.post("/refresh", response_model=TokenPair)
@limiter.limit("30/minute")
def refresh_access_token(
    request: Request,
    payload: RefreshTokenRequest,
    db: Session = Depends(get_db_session),
):
    """Exchange a valid refresh token for a fresh access + refresh token pair."""
    decoded = decode_token(payload.refresh_token, expected_type="refresh")
    user_id = decoded.get("sub")
    role = decoded.get("role")

    if role == "worker":
        user = db.get(Worker, user_id)
    elif role == "contractor":
        user = db.get(Contractor, user_id)
    else:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid role")

    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User no longer exists")

    return TokenPair(
        access_token=create_access_token(user.id, role),
        refresh_token=create_refresh_token(user.id, role),
        role=role,
    )


@router.post("/google")
@limiter.limit("20/minute")
def google_oauth_login(
    request: Request,
    req: GoogleOAuthRequest,
    db: Session = Depends(get_db_session),
):
    """
    Sign in or register via Firebase Google OAuth.
    Uses google_uid as a dedicated column instead of polluting the phone field.
    """
    if req.role == "worker":
        user = db.scalar(select(Worker).where(Worker.google_uid == req.google_uid))
        if not user and req.email:
            user = db.scalar(select(Worker).where(Worker.email == req.email))
        if not user:
            # Create a verified worker profile using a unique google-prefixed placeholder phone if none provided
            user = Worker(
                name=req.name or "Daksh Worker",
                email=req.email or "",
                phone=f"g-{req.google_uid[:20]}",
                google_uid=req.google_uid,
                skill="General Helper",
                location="India",
                photo=req.photo or "",
                is_verified=True,
                trust_score=60,
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        elif not user.google_uid:
            user.google_uid = req.google_uid
            user.is_verified = True
            db.commit()
            db.refresh(user)

        tokens = TokenPair(
            access_token=create_access_token(user.id, "worker"),
            refresh_token=create_refresh_token(user.id, "worker"),
            role="worker",
        )
        return {
            "success": True,
            "worker": WorkerPublic.model_validate(user).model_dump(),
            "tokens": tokens.model_dump(),
        }

    # Contractor Google OAuth
    contractor = db.scalar(select(Contractor).where(Contractor.google_uid == req.google_uid))
    if not contractor and req.email:
        contractor = db.scalar(select(Contractor).where(Contractor.email == req.email))
    if not contractor:
        contractor = Contractor(
            name=req.name or "Daksh Contractor",
            email=req.email or "",
            phone=f"g-{req.google_uid[:20]}",
            google_uid=req.google_uid,
            company_name=req.name or "",
            photo=req.photo or "",
            trust_score=60,
        )
        db.add(contractor)
        db.commit()
        db.refresh(contractor)
    elif not contractor.google_uid:
        contractor.google_uid = req.google_uid
        db.commit()
        db.refresh(contractor)

    tokens = TokenPair(
        access_token=create_access_token(contractor.id, "contractor"),
        refresh_token=create_refresh_token(contractor.id, "contractor"),
        role="contractor",
    )
    return {
        "success": True,
        "contractor": ContractorPublic.model_validate(contractor).model_dump(),
        "tokens": tokens.model_dump(),
    }


@router.get("/me")
def get_me(auth=Depends(get_current_user)):
    """Return the currently authenticated worker or contractor."""
    if auth["role"] == "worker":
        return {"role": "worker", "user": WorkerPublic.model_validate(auth["user"]).model_dump()}
    return {"role": "contractor", "user": ContractorPublic.model_validate(auth["user"]).model_dump()}
