"""
Jobs Router for DAKSH 2.0.
Handles job posting, paginated listing, applications, wage suggestions,
and atomic job completion + worker payout.
"""

from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from db import get_db_session
from models import Contract, Contractor, Job, JobApplication, Worker
from schemas import JobApplicationRequest, JobCreate, JobPublic
from security import get_current_contractor, get_current_user, get_current_worker
from services.trust_score import compute_worker_trust_score

router = APIRouter(prefix="/api/jobs", tags=["Jobs"])

WAGE_MAP = {
    "Mason": {"min": 800, "recommended": 950, "max": 1200},
    "Electrician": {"min": 900, "recommended": 1100, "max": 1500},
    "Plumber": {"min": 850, "recommended": 1000, "max": 1350},
    "Carpenter": {"min": 850, "recommended": 1000, "max": 1300},
    "Painter": {"min": 700, "recommended": 850, "max": 1100},
    "Welder": {"min": 950, "recommended": 1150, "max": 1500},
    "Tile Fitter": {"min": 850, "recommended": 1050, "max": 1400},
    "Crane Operator": {"min": 1200, "recommended": 1500, "max": 2000},
    "General Helper": {"min": 550, "recommended": 650, "max": 800},
}


@router.get("/suggest-wage/{skill}")
def suggest_wage(skill: str):
    """Suggest fair daily wage range for a construction skill."""
    info = WAGE_MAP.get(skill, {"min": 650, "recommended": 800, "max": 1100})
    return {"skill": skill, **info, "currency": "INR"}


@router.get("/worker/{worker_id}/applications")
def get_worker_applications(
    worker_id: str,
    db: Session = Depends(get_db_session),
):
    """Get all job applications submitted by a worker."""
    rows = db.execute(
        select(JobApplication, Job)
        .join(Job, JobApplication.job_id == Job.id)
        .where(JobApplication.worker_id == worker_id)
        .order_by(JobApplication.applied_at.desc())
    ).all()

    applications = []
    for app, job in rows:
        applications.append({
            "id": app.id,
            "job_id": app.job_id,
            "worker_id": app.worker_id,
            "status": app.status,
            "applied_at": app.applied_at,
            "title": job.title,
            "location": job.location,
            "wage_per_day": job.wage_per_day,
            "duration_days": job.duration_days,
            "contractor_name": job.contractor_name,
            "job_status": job.status,
        })
    return {"applications": applications}


@router.get("/contractor/{contractor_identifier}/posted")
def get_contractor_jobs(
    contractor_identifier: str,
    db: Session = Depends(get_db_session),
):
    """Get jobs posted by contractor ID or name, including applicant counts."""
    jobs = db.scalars(
        select(Job)
        .where(
            (Job.contractor_id == contractor_identifier)
            | (Job.contractor_name == contractor_identifier)
        )
        .order_by(Job.created_at.desc())
    ).all()

    result = []
    for job in jobs:
        j_dict = JobPublic.model_validate(job).model_dump()
        j_dict["applicant_count"] = db.scalar(
            select(func.count(JobApplication.id)).where(JobApplication.job_id == job.id)
        ) or 0
        result.append(j_dict)
    return {"jobs": result}


@router.post("", status_code=status.HTTP_201_CREATED)
def create_job(
    req: JobCreate,
    contractor: Contractor = Depends(get_current_contractor),
    db: Session = Depends(get_db_session),
):
    """Create a new job posting (authenticated contractor)."""
    job = Job(
        contractor_id=contractor.id,
        contractor_name=req.contractor_name or contractor.company_name or contractor.name,
        contractor_phone=req.contractor_phone or contractor.phone,
        title=req.title.strip(),
        skill_needed=req.skill_needed.strip(),
        location=req.location.strip(),
        workers_needed=req.workers_needed,
        duration_days=req.duration_days,
        wage_per_day=req.wage_per_day,
        status="open",
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return {"success": True, "job": JobPublic.model_validate(job).model_dump()}


@router.get("")
def list_jobs(
    skill: Optional[str] = None,
    status_filter: Optional[str] = Query("open", alias="status"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db_session),
):
    """List jobs with pagination and optional skill/status filters."""
    stmt = select(Job).order_by(Job.created_at.desc())
    if status_filter and status_filter != "all":
        stmt = stmt.where(Job.status == status_filter)
    if skill:
        stmt = stmt.where(Job.skill_needed.ilike(f"%{skill}%"))
    jobs = db.scalars(stmt.offset(offset).limit(limit)).all()
    return {
        "jobs": [JobPublic.model_validate(j).model_dump() for j in jobs],
        "count": len(jobs),
        "limit": limit,
        "offset": offset,
    }


@router.get("/{job_id}")
def get_job(job_id: str, db: Session = Depends(get_db_session)):
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return {"job": JobPublic.model_validate(job).model_dump()}


@router.post("/{job_id}/apply")
def apply_to_job(
    job_id: str,
    req: Optional[JobApplicationRequest] = None,
    worker: Worker = Depends(get_current_worker),
    db: Session = Depends(get_db_session),
):
    """Apply to an open job (authenticated worker)."""
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.status != "open":
        raise HTTPException(status_code=400, detail="Job is no longer open")

    existing = db.scalar(
        select(JobApplication).where(
            JobApplication.job_id == job_id,
            JobApplication.worker_id == worker.id,
        )
    )
    if existing:
        return {"success": True, "message": "Already applied", "application_id": existing.id}

    app = JobApplication(job_id=job_id, worker_id=worker.id, status="pending")
    db.add(app)
    db.commit()
    db.refresh(app)
    return {"success": True, "application_id": app.id, "status": app.status}


@router.get("/{job_id}/applicants")
def get_job_applicants(job_id: str, db: Session = Depends(get_db_session)):
    """List all applicants for a job."""
    rows = db.execute(
        select(JobApplication, Worker)
        .join(Worker, JobApplication.worker_id == Worker.id)
        .where(JobApplication.job_id == job_id)
        .order_by(JobApplication.applied_at.desc())
    ).all()

    applicants = []
    for app, w in rows:
        applicants.append({
            "application_id": app.id,
            "application_status": app.status,
            "applied_at": app.applied_at,
            "id": w.id,
            "name": w.name,
            "phone": w.phone,
            "skill": w.skill,
            "location": w.location,
            "trust_score": w.trust_score,
            "jobs_completed": w.jobs_completed,
            "photo": w.photo,
        })
    return {"applicants": applicants}


@router.post("/{job_id}/applications/{application_id}/{decision}")
def decide_application(
    job_id: str,
    application_id: str,
    decision: str,
    contractor: Contractor = Depends(get_current_contractor),
    db: Session = Depends(get_db_session),
):
    """Contractor accepts or rejects a worker's application."""
    if decision not in ("accept", "reject"):
        raise HTTPException(status_code=400, detail="Decision must be 'accept' or 'reject'")

    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.contractor_id and job.contractor_id != contractor.id:
        raise HTTPException(status_code=403, detail="Not your job posting")

    app = db.get(JobApplication, application_id)
    if not app or app.job_id != job_id:
        raise HTTPException(status_code=404, detail="Application not found")

    app.status = "accepted" if decision == "accept" else "rejected"

    if decision == "accept":
        existing_contract = db.scalar(
            select(Contract).where(
                Contract.job_id == job_id,
                Contract.worker_id == app.worker_id,
            )
        )
        if not existing_contract:
            total = job.wage_per_day * job.duration_days
            db.add(Contract(
                worker_id=app.worker_id,
                job_id=job_id,
                total_amount=total,
                status="pending",
            ))

    db.commit()
    return {"success": True, "application_id": app.id, "status": app.status}


@router.post("/{job_id}/complete-and-pay")
def complete_job_and_pay(
    job_id: str,
    contractor: Contractor = Depends(get_current_contractor),
    db: Session = Depends(get_db_session),
):
    """
    Atomically mark job completed, pay all accepted (or pending if quick-complete) workers,
    update trust scores, and mark contracts completed.
    """
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.contractor_id and job.contractor_id != contractor.id:
        raise HTTPException(status_code=403, detail="Not authorized to complete this job")
    if job.status == "completed":
        raise HTTPException(status_code=400, detail="Job is already completed")

    apps = db.scalars(
        select(JobApplication).where(
            JobApplication.job_id == job_id,
            JobApplication.status.in_(["accepted", "pending"]),
        )
    ).all()

    total_payout = job.wage_per_day * job.duration_days
    paid_workers = []
    now = datetime.now(timezone.utc)

    for app in apps:
        if app.status == "rejected":
            continue
        app.status = "completed"
        worker = db.get(Worker, app.worker_id)
        if worker:
            worker.earnings = (worker.earnings or 0.0) + total_payout
            worker.jobs_completed = (worker.jobs_completed or 0) + 1
            worker.trust_score = compute_worker_trust_score(worker)["total_score"]
            paid_workers.append({
                "worker_id": worker.id,
                "name": worker.name,
                "amount_paid": total_payout,
            })

        contract = db.scalar(
            select(Contract).where(Contract.job_id == job_id, Contract.worker_id == app.worker_id)
        )
        if contract:
            contract.status = "completed"
            contract.completed_at = now

    job.status = "completed"
    db.commit()

    return {
        "success": True,
        "job_id": job_id,
        "total_per_worker": total_payout,
        "workers_paid": paid_workers,
    }
