"""
Autonomous Background Agents for DAKSH 2.0.
Uses shared SQLAlchemy session context, persists agent logs to DB,
and supports graceful cancellation on shutdown.
"""

import asyncio
import logging
from collections import deque
from datetime import datetime, timezone
from typing import Dict, List

from sqlalchemy import select

from config import get_settings
from db import db_context
from models import AgentLog, Job, Match, Worker

logger = logging.getLogger("daksh.agents")

agent_logs: deque[Dict] = deque(maxlen=100)


def log_agent_action(agent: str, action: str, message: str, status: str = "info") -> None:
    """Record an agent action both in memory (for fast reads) and in the database."""
    entry = {
        "agent": agent,
        "action": action,
        "message": message,
        "status": status,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    agent_logs.appendleft(entry)
    try:
        with db_context() as db:
            db.add(AgentLog(agent=agent, action=action, message=message, status=status))
            db.commit()
    except Exception as exc:
        logger.warning("Failed to persist agent log: %s", exc)


def get_recent_agent_logs(limit: int = 50) -> List[Dict]:
    """Return recent agent logs from memory or fallback to DB."""
    if agent_logs:
        return list(agent_logs)[:limit]
    with db_context() as db:
        rows = db.scalars(
            select(AgentLog).order_by(AgentLog.created_at.desc()).limit(limit)
        ).all()
        return [
            {
                "agent": r.agent,
                "action": r.action,
                "message": r.message,
                "status": r.status,
                "timestamp": r.created_at.isoformat() if r.created_at else "",
            }
            for r in rows
        ]


async def run_thekedaar_cycle() -> int:
    """Scan open jobs and match top-trust-score workers by skill."""
    created_count = 0
    with db_context() as db:
        open_jobs = db.scalars(select(Job).where(Job.status == "open")).all()
        for job in open_jobs:
            matching_workers = db.scalars(
                select(Worker)
                .where(Worker.skill.ilike(f"%{job.skill_needed}%"))
                .order_by(Worker.trust_score.desc())
                .limit(5)
            ).all()

            for worker in matching_workers:
                exists = db.scalar(
                    select(Match).where(Match.job_id == job.id, Match.worker_id == worker.id)
                )
                if exists:
                    continue

                score = min(100, (worker.trust_score or 50) + 20)
                db.add(Match(
                    job_id=job.id,
                    worker_id=worker.id,
                    match_score=score,
                    status="suggested",
                ))
                created_count += 1
                log_agent_action(
                    agent="ThekedaarAgent",
                    action="MATCH_FOUND",
                    message=f"Matched {worker.name} ({worker.skill}, Trust {worker.trust_score}) -> '{job.title}' ({score}%)",
                    status="success",
                )
        db.commit()
    return created_count


async def start_agents(stop_event: asyncio.Event | None = None) -> None:
    """Autonomous background loop with graceful shutdown."""
    settings = get_settings()
    interval = max(10, settings.AGENT_POLL_INTERVAL_SECONDS)
    log_agent_action("System", "BOOT", "Autonomous agent orchestrator started", "info")

    while True:
        if stop_event and stop_event.is_set():
            break
        try:
            await run_thekedaar_cycle()
        except asyncio.CancelledError:
            logger.info("Agent loop cancelled cleanly")
            break
        except Exception as exc:
            logger.exception("Error in ThekedaarAgent cycle: %s", exc)
            log_agent_action("ThekedaarAgent", "ERROR", f"Cycle error: {type(exc).__name__}", "warning")

        try:
            if stop_event:
                await asyncio.wait_for(stop_event.wait(), timeout=interval)
            else:
                await asyncio.sleep(interval)
        except asyncio.TimeoutError:
            continue
        except asyncio.CancelledError:
            break
