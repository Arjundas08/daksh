"""
Pydantic v2 Request & Response Schemas (DTOs) for DAKSH 2.0.
Guarantees strict input validation and ensures sensitive fields (password_hash) are never serialized.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field


# ─── Auth & Token Schemas ────────────────────────────────────────────────────

class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    role: str


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class GoogleOAuthRequest(BaseModel):
    id_token: Optional[str] = None
    email: Optional[str] = ""
    name: Optional[str] = ""
    google_uid: str = Field(..., min_length=4, max_length=128)
    photo: Optional[str] = ""
    role: str = Field("worker", pattern="^(worker|contractor)$")


# ─── Worker Schemas ──────────────────────────────────────────────────────────

class WorkerRegister(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    email: str = Field("", max_length=255)
    phone: str = Field(..., min_length=6, max_length=32)
    password: str = Field("", max_length=128)
    skill: str = Field(..., min_length=2, max_length=64)
    location: str = Field("", max_length=160)
    experience: str = Field("", max_length=120)
    photo: str = ""
    google_uid: str = ""


class WorkerLogin(BaseModel):
    phone: str = Field(..., min_length=3, max_length=120)
    password: str = Field(..., min_length=1, max_length=128)


class WorkerUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=120)
    email: Optional[str] = Field(None, max_length=255)
    skill: Optional[str] = Field(None, min_length=2, max_length=64)
    location: Optional[str] = Field(None, max_length=160)
    experience: Optional[str] = Field(None, max_length=120)
    photo: Optional[str] = None


class WorkerPublic(BaseModel):
    """Public/authenticated worker representation — never exposes password_hash."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    email: str = ""
    phone: str
    skill: str
    location: str = ""
    experience: str = ""
    photo: str = ""
    trust_score: int = 50
    earnings: float = 0.0
    jobs_completed: int = 0
    is_verified: bool = False
    created_at: Optional[datetime] = None


class WorkerAuthResponse(BaseModel):
    success: bool = True
    worker: WorkerPublic
    tokens: TokenPair


# ─── Contractor Schemas ──────────────────────────────────────────────────────

class ContractorRegister(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    email: str = Field("", max_length=255)
    phone: str = Field(..., min_length=6, max_length=32)
    password: str = Field(..., min_length=6, max_length=128)
    company_name: str = Field("", max_length=160)
    photo: str = ""


class ContractorLogin(BaseModel):
    phone: str = Field(..., min_length=3, max_length=120)
    password: str = Field(..., min_length=1, max_length=128)


class ContractorPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    email: str = ""
    phone: str
    company_name: str = ""
    photo: str = ""
    trust_score: int = 50
    created_at: Optional[datetime] = None


class ContractorAuthResponse(BaseModel):
    success: bool = True
    contractor: ContractorPublic
    tokens: TokenPair


# ─── Job & Application Schemas ───────────────────────────────────────────────

class JobCreate(BaseModel):
    contractor_name: Optional[str] = Field(None, max_length=120)
    contractor_phone: Optional[str] = Field("", max_length=32)
    title: str = Field(..., min_length=3, max_length=200)
    skill_needed: str = Field(..., min_length=2, max_length=64)
    location: str = Field(..., min_length=2, max_length=160)
    workers_needed: int = Field(1, ge=1, le=500)
    duration_days: int = Field(1, ge=1, le=365)
    wage_per_day: float = Field(..., gt=0, le=100000)


class JobPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    contractor_id: Optional[str] = None
    contractor_name: str
    contractor_phone: str = ""
    title: str
    skill_needed: str
    location: str
    workers_needed: int
    duration_days: int
    wage_per_day: float
    status: str
    created_at: Optional[datetime] = None


class JobApplicationRequest(BaseModel):
    worker_id: Optional[str] = None


# ─── Contract Schemas ────────────────────────────────────────────────────────

class ContractCreate(BaseModel):
    worker_id: str
    job_id: str
    total_amount: float = Field(..., gt=0)


class ContractPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    worker_id: str
    job_id: str
    total_amount: float
    status: str
    signed_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: Optional[datetime] = None


# ─── Chat & Safety Schemas ───────────────────────────────────────────────────

class ChatMessageRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)
    language: str = Field("hi", pattern="^(en|hi|te|mr|ta|kn|bn)$")
    worker_id: Optional[str] = None
    worker_name: str = "Dost"
    worker_skill: str = "Worker"


class TrustScoreBreakdown(BaseModel):
    worker_id: str
    total_score: int
    tier: str
    components: Dict[str, Any]
    verified_badges: List[str]
