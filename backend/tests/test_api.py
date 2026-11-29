"""
End-to-End Integration Tests for DAKSH 2.0 Backend.
Uses an isolated SQLite test database via FastAPI TestClient.
"""

import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Point DATABASE_URL to an isolated test DB before importing app
TEST_DB = Path(__file__).resolve().parent / "test_daksh.db"
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB.as_posix()}"
os.environ["ENABLE_BACKGROUND_AGENTS"] = "false"
os.environ["SECRET_KEY"] = "test-secret-key-at-least-32-characters-long"

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from main import app  # noqa: E402
from db import engine  # noqa: E402
from models import Base  # noqa: E402


@pytest.fixture(autouse=True, scope="module")
def setup_test_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    engine.dispose()
    if TEST_DB.exists():
        TEST_DB.unlink()


client = TestClient(app)


def test_health_endpoints():
    r1 = client.get("/healthz")
    assert r1.status_code == 200
    assert r1.json()["status"] == "alive"

    r2 = client.get("/readyz")
    assert r2.status_code == 200
    assert r2.json()["database"] == "connected"


def test_worker_register_login_and_no_password_leak():
    reg = client.post(
        "/api/workers/register",
        json={
            "name": "Arjun Das",
            "phone": "9998887771",
            "password": "StrongPassword123",
            "skill": "Mason",
            "location": "Hyderabad, TS",
            "experience": "5 years",
        },
    )
    assert reg.status_code == 201
    data = reg.json()
    assert data["success"] is True
    assert "password" not in data["worker"]
    assert "password_hash" not in data["worker"]
    assert data["tokens"]["access_token"]
    worker_id = data["worker"]["id"]

    # Wrong password rejected
    bad = client.post(
        "/api/workers/login",
        json={"phone": "9998887771", "password": "WrongPassword"},
    )
    assert bad.status_code == 401

    # Valid login succeeds
    good = client.post(
        "/api/workers/login",
        json={"phone": "9998887771", "password": "StrongPassword123"},
    )
    assert good.status_code == 200
    tokens = good.json()["tokens"]

    # /api/auth/me works with Bearer token
    me = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
    )
    assert me.status_code == 200
    assert me.json()["user"]["id"] == worker_id

    # /api/auth/refresh issues new token pair
    refreshed = client.post(
        "/api/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert refreshed.status_code == 200
    assert refreshed.json()["access_token"]


def test_job_lifecycle_and_public_qr_verify():
    # Register contractor
    c_reg = client.post(
        "/api/contractors/register",
        json={
            "name": "Vikram Builder",
            "phone": "8887776661",
            "password": "ContractorPass123",
            "company_name": "Vikram Infra",
        },
    )
    assert c_reg.status_code == 201
    c_token = c_reg.json()["tokens"]["access_token"]

    # Login worker
    w_login = client.post(
        "/api/workers/login",
        json={"phone": "9998887771", "password": "StrongPassword123"},
    )
    w_id = w_login.json()["worker"]["id"]
    w_token = w_login.json()["tokens"]["access_token"]

    # Unauthenticated job post is blocked
    unauth_job = client.post(
        "/api/jobs",
        json={
            "title": "Unauthorized Job",
            "skill_needed": "Mason",
            "location": "Hyderabad",
            "workers_needed": 2,
            "duration_days": 5,
            "wage_per_day": 950,
        },
    )
    assert unauth_job.status_code == 401

    # Authenticated contractor creates job
    job_res = client.post(
        "/api/jobs",
        headers={"Authorization": f"Bearer {c_token}"},
        json={
            "title": "Metro Pillar Brickwork",
            "skill_needed": "Mason",
            "location": "Hyderabad",
            "workers_needed": 2,
            "duration_days": 4,
            "wage_per_day": 1000,
        },
    )
    assert job_res.status_code == 201
    job_id = job_res.json()["job"]["id"]

    # Worker applies
    app_res = client.post(
        f"/api/jobs/{job_id}/apply",
        headers={"Authorization": f"Bearer {w_token}"},
        json={"worker_id": w_id},
    )
    assert app_res.status_code == 200
    app_id = app_res.json()["application_id"]

    # Contractor accepts application (creates contract)
    accept_res = client.post(
        f"/api/jobs/{job_id}/applications/{app_id}/accept",
        headers={"Authorization": f"Bearer {c_token}"},
    )
    assert accept_res.status_code == 200

    # Contractor completes job & pays worker atomically
    pay_res = client.post(
        f"/api/jobs/{job_id}/complete-and-pay",
        headers={"Authorization": f"Bearer {c_token}"},
    )
    assert pay_res.status_code == 200
    assert pay_res.json()["total_per_worker"] == 4000.0
    assert len(pay_res.json()["workers_paid"]) == 1

    # Public QR Verification endpoint reflects completed job & dynamic trust score
    verify_res = client.get(f"/api/workers/{w_id}/verify")
    assert verify_res.status_code == 200
    v_data = verify_res.json()
    assert v_data["verified"] is True
    assert v_data["worker"]["jobs_completed"] == 1
    assert v_data["trust_score"]["total_score"] >= 40
    assert len(v_data["recent_completed_jobs"]) == 1
