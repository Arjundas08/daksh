"""
Contractors Router for DAKSH 2.0.
Handles contractor registration, Argon2/JWT login, and phone verification checks.
"""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from db import get_db_session
from models import Contractor
from schemas import (
    ContractorAuthResponse,
    ContractorLogin,
    ContractorPublic,
    ContractorRegister,
    TokenPair,
)
from security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    limiter,
    verify_password,
)

router = APIRouter(prefix="/api/contractors", tags=["Contractors"])


def _issue_contractor_tokens(contractor: Contractor) -> TokenPair:
    return TokenPair(
        access_token=create_access_token(contractor.id, "contractor"),
        refresh_token=create_refresh_token(contractor.id, "contractor"),
        role="contractor",
    )


@router.post("/register", response_model=ContractorAuthResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit("10/minute")
def register_contractor(
    request: Request,
    req: ContractorRegister,
    db: Session = Depends(get_db_session),
):
    """Register a new contractor with Argon2 password hashing."""
    existing = db.scalar(select(Contractor).where(Contractor.phone == req.phone.strip()))
    if existing:
        raise HTTPException(status_code=409, detail="Phone number already registered")

    contractor = Contractor(
        name=req.name.strip(),
        email=req.email.strip(),
        phone=req.phone.strip(),
        password_hash=hash_password(req.password),
        company_name=req.company_name.strip(),
        photo=req.photo,
    )
    db.add(contractor)
    db.commit()
    db.refresh(contractor)

    return ContractorAuthResponse(
        contractor=ContractorPublic.model_validate(contractor),
        tokens=_issue_contractor_tokens(contractor),
    )


@router.post("/login", response_model=ContractorAuthResponse)
@limiter.limit("15/minute")
def login_contractor(
    request: Request,
    req: ContractorLogin,
    db: Session = Depends(get_db_session),
):
    """Authenticate a contractor with phone/email and Argon2 password."""
    identifier = req.phone.strip()
    contractor = db.scalar(
        select(Contractor).where((Contractor.phone == identifier) | (Contractor.email == identifier))
    )
    if not contractor:
        raise HTTPException(status_code=404, detail="Account not found")

    if not contractor.password_hash or not verify_password(req.password, contractor.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    return ContractorAuthResponse(
        contractor=ContractorPublic.model_validate(contractor),
        tokens=_issue_contractor_tokens(contractor),
    )


@router.post("/check-phone")
@limiter.limit("30/minute")
def check_contractor_phone(request: Request, req: dict, db: Session = Depends(get_db_session)):
    """Check if a contractor phone number exists."""
    phone = (req.get("phone") or "").strip()
    if not phone:
        raise HTTPException(status_code=400, detail="Phone is required")
    contractor = db.scalar(select(Contractor).where(Contractor.phone == phone))
    if contractor:
        return {"exists": True, "contractor": ContractorPublic.model_validate(contractor).model_dump()}
    return {"exists": False}
