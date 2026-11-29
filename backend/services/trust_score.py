"""
Dynamic Trust Score Engine for DAKSH 2.0.
Computes an auditable 0-100 worker trust score based on real platform activity.
"""

from typing import Any, Dict, List
from models import Worker


def compute_worker_trust_score(
    worker: Worker,
    signed_contracts_count: int = 0,
    completed_contracts_count: int = 0,
) -> Dict[str, Any]:
    """
    Calculate a transparent 0-100 Trust Score breakdown:
    - Base Identity & Profile Completeness: up to 25 pts
    - Verified Status / Google OAuth: up to 15 pts
    - Completed Jobs Track Record: up to 35 pts
    - Signed & Honored Contracts: up to 15 pts
    - Safety & Platform Engagement: up to 10 pts
    """
    profile_pts = 10
    if worker.location:
        profile_pts += 5
    if worker.experience:
        profile_pts += 5
    if worker.photo:
        profile_pts += 5

    verified_pts = 15 if (worker.is_verified or worker.google_uid) else 5
    jobs_pts = min(35, (worker.jobs_completed or 0) * 7)
    contract_pts = min(15, signed_contracts_count * 3 + completed_contracts_count * 5)
    safety_pts = min(10, 4 + (worker.safety_ack_count or 0) * 2)

    total = min(100, profile_pts + verified_pts + jobs_pts + contract_pts + safety_pts)

    if total >= 85:
        tier = "Platinum"
    elif total >= 70:
        tier = "Gold"
    elif total >= 55:
        tier = "Silver"
    else:
        tier = "Starter"

    badges: List[str] = []
    if worker.is_verified or worker.google_uid:
        badges.append("Identity Verified")
    if (worker.jobs_completed or 0) >= 1:
        badges.append("Field Tested")
    if (worker.jobs_completed or 0) >= 5:
        badges.append("Veteran Pro")
    if worker.photo and worker.location and worker.experience:
        badges.append("Complete Profile")
    if total >= 80:
        badges.append("High Trust")

    return {
        "worker_id": worker.id,
        "total_score": total,
        "tier": tier,
        "components": {
            "profile_completeness": {"score": profile_pts, "max": 25},
            "identity_verification": {"score": verified_pts, "max": 15},
            "completed_jobs": {"score": jobs_pts, "max": 35},
            "contract_reliability": {"score": contract_pts, "max": 15},
            "safety_compliance": {"score": safety_pts, "max": 10},
        },
        "verified_badges": badges,
    }
