"""
Contracts Router for DAKSH 2.0.
Enforces clean state transitions (pending -> signed -> completed) and prevents duplicates.
"""

from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from db import get_db_session
from models import Contract, Job, Worker
from schemas import ContractCreate, ContractPublic
from security import get_current_user
from services.trust_score import compute_worker_trust_score

router = APIRouter(prefix="/api/contracts", tags=["Contracts"])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_contract(
    req: ContractCreate,
    _auth=Depends(get_current_user),
    db: Session = Depends(get_db_session),
):
    """Create a new contract between a worker and a job."""
    worker = db.get(Worker, req.worker_id)
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")
    job = db.get(Job, req.job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.status != "open":
        raise HTTPException(status_code=400, detail="Job is not open")

    existing = db.scalar(
        select(Contract).where(Contract.worker_id == req.worker_id, Contract.job_id == req.job_id)
    )
    if existing:
        raise HTTPException(status_code=409, detail="Contract already exists for this worker and job")

    contract = Contract(
        worker_id=req.worker_id,
        job_id=req.job_id,
        total_amount=req.total_amount,
        status="pending",
    )
    db.add(contract)
    db.commit()
    db.refresh(contract)
    return {"success": True, "contract": ContractPublic.model_validate(contract).model_dump()}


@router.get("")
def list_contracts(
    worker_id: str | None = None,
    job_id: str | None = None,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db_session),
):
    """List contracts with pagination and optional filters."""
    stmt = select(Contract).order_by(Contract.created_at.desc())
    if worker_id:
        stmt = stmt.where(Contract.worker_id == worker_id)
    if job_id:
        stmt = stmt.where(Contract.job_id == job_id)
    contracts = db.scalars(stmt.offset(offset).limit(limit)).all()
    return {
        "contracts": [ContractPublic.model_validate(c).model_dump() for c in contracts],
        "count": len(contracts),
    }


@router.post("/{contract_id}/sign")
def sign_contract(
    contract_id: str,
    auth=Depends(get_current_user),
    db: Session = Depends(get_db_session),
):
    """Sign a pending contract (worker or contractor)."""
    contract = db.get(Contract, contract_id)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    if contract.status != "pending":
        raise HTTPException(status_code=400, detail=f"Cannot sign contract in '{contract.status}' state")

    if auth["role"] == "worker" and contract.worker_id != auth["id"]:
        raise HTTPException(status_code=403, detail="Not your contract")

    contract.status = "signed"
    contract.signed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(contract)
    return {"success": True, "contract": ContractPublic.model_validate(contract).model_dump()}


@router.post("/{contract_id}/complete")
def complete_contract(
    contract_id: str,
    _auth=Depends(get_current_user),
    db: Session = Depends(get_db_session),
):
    """Complete a signed contract and credit worker earnings + trust score."""
    contract = db.get(Contract, contract_id)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    if contract.status != "signed":
        raise HTTPException(status_code=400, detail="Contract must be signed before completion")

    contract.status = "completed"
    contract.completed_at = datetime.now(timezone.utc)

    worker = db.get(Worker, contract.worker_id)
    if worker:
        worker.earnings = (worker.earnings or 0.0) + contract.total_amount
        worker.jobs_completed = (worker.jobs_completed or 0) + 1
        worker.trust_score = compute_worker_trust_score(worker)["total_score"]

    db.commit()
    db.refresh(contract)
    return {"success": True, "contract": ContractPublic.model_validate(contract).model_dump()}
