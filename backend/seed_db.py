"""
Safe Development Seeder for DAKSH 2.0.
Never drops or deletes production databases; inserts demo data idempotently with Argon2 passwords.
"""

import sys
from sqlalchemy import select

from config import get_settings
from db import db_context, init_db
from models import Contractor, Job, Worker
from security import hash_password


def seed():
    settings = get_settings()
    if settings.is_production:
        print("ERROR: Refusing to run seed_db.py in production environment!")
        sys.exit(1)

    init_db()
    demo_pw = hash_password("Daksh@123")

    with db_context() as db:
        if not db.scalar(select(Worker).where(Worker.phone == "9876543210")):
            db.add_all([
                Worker(
                    name="Ramesh Kumar",
                    phone="9876543210",
                    password_hash=demo_pw,
                    skill="Mason",
                    location="Hyderabad, TS",
                    experience="6 years",
                    trust_score=88,
                    earnings=18500.0,
                    jobs_completed=4,
                    is_verified=True,
                ),
                Worker(
                    name="Suresh Yadav",
                    phone="9876543211",
                    password_hash=demo_pw,
                    skill="Electrician",
                    location="Bengaluru, KA",
                    experience="4 years",
                    trust_score=76,
                    earnings=12400.0,
                    jobs_completed=2,
                    is_verified=True,
                ),
            ])

        contractor = db.scalar(select(Contractor).where(Contractor.phone == "9000011111"))
        if not contractor:
            contractor = Contractor(
                name="Vikram Infra",
                phone="9000011111",
                password_hash=demo_pw,
                company_name="Vikram BuildTech Pvt Ltd",
                trust_score=85,
            )
            db.add(contractor)
            db.flush()

        if not db.scalar(select(Job).limit(1)):
            db.add_all([
                Job(
                    contractor_id=contractor.id,
                    contractor_name=contractor.company_name,
                    contractor_phone=contractor.phone,
                    title="Commercial Tower Brickwork",
                    skill_needed="Mason",
                    location="Gachibowli, Hyderabad",
                    workers_needed=6,
                    duration_days=10,
                    wage_per_day=950.0,
                    status="open",
                ),
                Job(
                    contractor_id=contractor.id,
                    contractor_name=contractor.company_name,
                    contractor_phone=contractor.phone,
                    title="3-Phase Wiring & Panel Setup",
                    skill_needed="Electrician",
                    location="HITEC City, Hyderabad",
                    workers_needed=3,
                    duration_days=7,
                    wage_per_day=1150.0,
                    status="open",
                ),
            ])

        db.commit()
    print("[Seed] Demo data ensured safely (demo password: Daksh@123)")


if __name__ == "__main__":
    seed()
