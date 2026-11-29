# DAKSH 2.0 — Digital Shram Protocol

**AI-powered, voice-first workforce platform for India's blue-collar construction workers** — featuring multilingual voice onboarding (Bhashini + Gemini), autonomous job matching (`ThekedaarAgent`), AI site safety audits (Gemini Vision), and a **Public QR Digital Credential & Dynamic Trust Score Engine**.

---

## Architecture Overview

```mermaid
flowchart LR
  U["Worker / Contractor / Verifier (React 19 + Vite + Tailwind)"] -->|HTTPS + JWT| API["FastAPI Backend (Gunicorn + Uvicorn)"]
  API --> DB["PostgreSQL 16 (SQLAlchemy 2.0 + Alembic)"]
  API --> AI["Google Gemini (Chat, Voice Extraction, Vision Safety)"]
  API --> BH["Bhashini ULCA (Async httpx ASR / TTS / NMT)"]
  API --> ST["Cloudinary / Local Storage (Validated Uploads)"]
  AG["ThekedaarAgent (Lifespan Background Loop)"] --> DB
```

---

## Production & Engineering Highlights

- **Security & Auth**: Argon2id password hashing (`argon2-cffi`), short-lived JWT access + refresh tokens (`PyJWT`), role-based access control (`worker` / `contractor`), Firebase Google OAuth integration, rate limiting (`slowapi`), and strict Pydantic v2 DTOs (passwords never serialized).
- **Database & Migrations**: SQLAlchemy 2.0 ORM supporting **PostgreSQL** in production (Neon / Supabase / Render) with **Alembic** versioned migrations and SQLite fallback for zero-friction local dev.
- **Async External Integrations**: Non-blocking `httpx.AsyncClient` for Bhashini ASR/TTS/NMT with pipeline config caching, centralized Gemini client, and validated media uploads (MIME + size checks + Cloudinary support).
- **Public QR Credential Verification (`/verify/:workerId`)**: Scannable QR codes on Worker Digital IDs resolve to a live verification page displaying an auditable **0–100 Dynamic Trust Score** breakdown, verified badges, and completed contract history.
- **Frontend Reliability**: `react-router-dom` with persistent JWT sessions + auto-refresh, `ErrorBoundary`, non-blocking Toast notifications, code-split lazy routes, and memory-safe camera/image previews.
- **DevOps & Testing**: `pytest` backend integration suite, `vitest` + React Testing Library frontend tests, multi-stage `Dockerfile`, `docker-compose.yml`, and GitHub Actions CI.

---

## Quick Start (Local Development)

### 1. Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate  |  macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
python seed_db.py   # optional demo data (password: Daksh@123)
uvicorn main:app --reload
```

### 2. Frontend
```bash
cp .env.example .env
npm install
npm run dev
```

### 3. Docker Compose (PostgreSQL + Backend)
```bash
docker compose up --build
```

---

## Running Tests

```bash
# Backend integration tests
cd backend && pytest -v

# Frontend unit/component tests & production build
npm test
npm run build
```

---

## Deployment

- **Backend (Render)**: Configured via [backend/render.yaml](backend/render.yaml) — runs `alembic upgrade head`, `gunicorn` with `UvicornWorker`, and `/readyz` health checks against Neon/Supabase PostgreSQL.
- **Frontend (Vercel)**: Configured via [vercel.json](vercel.json) SPA rewrites. Set `VITE_API_BASE_URL` and optional `VITE_FIREBASE_*` variables in Vercel Project Settings.
