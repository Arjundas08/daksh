<p align="center">
  <img src="public/favicon.svg" alt="DAKSH Logo" width="80" height="80" />
</p>

<h1 align="center">DAKSH 2.0</h1>

<p align="center">
  <strong>AI-Powered Labor Formalization Platform for Indian Construction Workers</strong>
</p>

<p align="center">
  <a href="https://daksh-coral.vercel.app">🌐 Live Demo</a> &nbsp;·&nbsp;
  <a href="https://daksh-api.vercel.app/docs">📡 API Docs</a> &nbsp;·&nbsp;
  <a href="#-quick-start">🚀 Quick Start</a> &nbsp;·&nbsp;
  <a href="#-features">✨ Features</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/React-19-61dafb?logo=react&logoColor=white" alt="React 19" />
  <img src="https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Gemini_AI-2.5_Flash-4285F4?logo=google&logoColor=white" alt="Gemini AI" />
  <img src="https://img.shields.io/badge/Bhashini-Voice_API-FF6F00" alt="Bhashini" />
  <img src="https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white" alt="PostgreSQL" />
  <img src="https://img.shields.io/badge/Tailwind_CSS-3.4-38bdf8?logo=tailwindcss&logoColor=white" alt="Tailwind CSS" />
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License" />
</p>

---

## 📖 What is DAKSH?

**DAKSH** (Digital Access & Knowledge System for Helpers) is a platform that helps India's **50 million+ construction workers** get formal recognition for their skills, find jobs, and build a trusted digital identity — all through their voice, in their own language.

India's construction industry is the second largest employer in the country, but most workers have no formal ID, no skill certificates, and no way to prove their work history. They depend on middlemen, get underpaid, and have zero safety net. DAKSH changes this.

**In simple terms:** A worker speaks into their phone in Hindi, Telugu, or English. The AI understands them, creates their professional profile, gives them a verifiable digital ID with a QR code, matches them with jobs, mentors them on safety and savings, and helps them build a Trust Score that grows with every job they complete.

---

## 🎯 The Problem We Are Solving

| Problem | How DAKSH Solves It |
|---------|-------------------|
| **No formal identity** — Workers can't prove their skills or experience | **Digital ID with QR code** — Scannable, verifiable credentials that anyone can check |
| **Language barrier** — Most platforms are English-only | **Voice-first + 3 languages** — Workers speak naturally in Hindi, Telugu, or English |
| **Middleman exploitation** — Workers lose 20-40% of wages to agents | **Direct job matching** — AI connects workers to contractors, no middleman needed |
| **Unsafe work sites** — 48,000+ construction deaths per year in India | **AI Safety Audit** — Camera-based hazard detection + daily safety warnings |
| **No track record** — Good workers can't prove reliability | **Dynamic Trust Score** — 5-component scoring that grows with every completed job |
| **Financial exclusion** — No savings guidance, no wage transparency | **Ustaad AI Mentor** — Personalized financial and career advice in workers' language |

---

## ✨ Features

### 🎤 Voice-First Registration
Workers don't need to type. They just speak into their phone — say their name, skill, location, and experience in Hindi, Telugu, or English. The app records their voice, sends it to the AI, and automatically extracts all their details to create a professional profile. Workers who prefer typing can use the traditional form instead.

**How it works:**
1. Worker taps "Register with Voice" and speaks naturally
2. Audio is captured using Web Audio API with a live 40-bar waveform visualizer
3. The recording is sent to the backend where Gemini AI listens and extracts: name, skill, location, experience
4. Worker reviews the extracted details and confirms
5. Profile is created with a Trust Score instantly calculated

### 🪪 Digital ID with QR Code
Every registered worker gets a Digital ID card with a QR code. This QR code links to a **public verification page** that anyone can access — no login needed. A contractor, a government inspector, or a potential employer can scan the QR and instantly see:
- Worker's name, skill, photo, and experience
- Current Trust Score with full breakdown
- Last 5 completed jobs with contractor names and payment amounts
- Member since date and verification badges

### 📊 Dynamic Trust Score Engine
The Trust Score is a number from 0 to 100 that represents how reliable a worker is. Unlike a simple rating system, it uses **5 real components** based on actual platform activity:

| Component | Max Points | How It Works |
|-----------|-----------|-------------|
| **Profile Completeness** | 25 | 10 base + 5 for location + 5 for experience + 5 for photo |
| **Identity Verification** | 15 | 15 if verified via Google OAuth, 5 if not verified |
| **Completed Jobs** | 35 | 7 points per completed job (up to 5 jobs to max out) |
| **Contract Reliability** | 15 | 3 per signed contract + 5 per completed contract |
| **Safety Compliance** | 10 | 4 base + 2 per safety acknowledgment |

**Trust Tiers:**
- 🏆 **Platinum** (85-100) — Top-tier worker, priority in job matching
- 🥇 **Gold** (70-84) — Consistently reliable
- 🥈 **Silver** (55-69) — Building a good track record
- 🌱 **Starter** (0-54) — Just getting started

**Badges earned:** Identity Verified, Field Tested (1+ jobs), Veteran Pro (5+ jobs), Complete Profile, High Trust (80+)

### 🤖 Ustaad AI Mentor Chatbot
"Ustaad" means "Master" or "Teacher" in Hindi. The Ustaad AI is a personal mentor chatbot that every worker can talk to. It is built on Google Gemini and knows each worker's real data (earnings, jobs completed, trust score) from the database. It gives advice on:
- **Wages** — "Am I being paid fairly for masonry work?"
- **Savings** — "How should I save money with ₹950/day income?"
- **Safety** — "What safety gear do I need for electrical work?"
- **Career growth** — "How can I increase my Trust Score?"

The chatbot responds in the worker's preferred language (Hindi, Telugu, or English) with warm, respectful tone. It includes **prompt injection guardrails** so it cannot be tricked into revealing system instructions.

Workers can also **speak** their question using voice input and **listen** to the answer using text-to-speech — all powered by Bhashini India's voice APIs.

### 🔍 AI Safety Audit (Gemini Vision)
Contractors can take a photo of their construction site (or upload one), and the AI analyzes it for:
- **Hazard Detection** — Exposed wires, unstable scaffolding, missing barriers
- **PPE Compliance** — Are workers wearing helmets, gloves, safety boots?
- **Safety Score** — 0-100 score displayed with an animated SVG gauge
- **Recommendations** — Specific actions to improve site safety

Each audit report is saved to the database with the image, so contractors build a safety history over time.

### 🕵️ 6 Autonomous AI Agents
DAKSH runs a system of 6 specialized AI agents that work in the background:

| Agent | Hindi Name | What It Does |
|-------|-----------|-------------|
| **ThekedaarAgent** | ठेकेदार | Scans open jobs, finds workers with matching skills, creates job matches sorted by Trust Score |
| **MunshiAgent** | मुंशी | Tracks payments, escrow balances, and wage compliance |
| **ResearchAgent** | — | Gathers market data on fair wages, labor laws, and industry trends |
| **ComplianceAgent** | — | Monitors contracts for labor law compliance and flags violations |
| **SurakshaAgent** | सुरक्षा | Monitors safety reports and triggers alerts for high-risk sites |
| **Orchestrator** | — | Coordinates all other agents, manages scheduling and priorities |

The **Agent Command Center** in the UI shows live logs of what each agent is doing — green for success, yellow for warnings, red for errors.

### 💼 Contractor Dashboard
Contractors get their own dashboard to:
- **Post Jobs** — Title, skill needed, location, number of workers, duration, daily wage
- **Get AI Wage Suggestions** — Fair wage ranges for each of the 9 skills (data from real market rates)
- **Review Applicants** — See each worker's name, skill, trust score, and completed jobs
- **Accept/Reject** workers with one click
- **Complete & Pay** — Mark a job done and automatically pay all accepted workers

### 💰 Escrow Wallet System
Workers have a digital wallet that shows:
- Total earnings from all completed jobs
- Recent transactions (which job, how much, when)
- Income growth simulator — "If you complete 2 more jobs this month, you'll earn ₹X"

### 🌍 Multilingual Support
The entire platform works in **3 languages**:
- 🇮🇳 **Hindi** (हिंदी) — Default language for North Indian workers
- 🇮🇳 **Telugu** (తెలుగు) — For workers from Andhra Pradesh and Telangana
- 🇬🇧 **English** — For contractors and English-speaking users

The language switcher is on the homepage. All hero text, button labels, feature descriptions, and even the AI chatbot responses switch language instantly. The backend voice APIs support **10 Indian languages** through Bhashini (Hindi, Telugu, Tamil, Kannada, Bengali, Marathi, Gujarati, Malayalam, and more).

### 🛡️ Safety Warning System
The Worker Dashboard shows a **safety warning modal** with:
- Today's weather conditions and how they affect construction work
- Predictive risk alerts (heat advisory, rain warning, air quality)
- Mandatory PPE checklist for the worker's specific skill
- Emergency contact numbers

### 📱 Public Credential Verification
Anyone can verify a worker's credentials without creating an account:
1. Scan the QR code on a worker's Digital ID
2. It opens a public page at `/verify/{worker_id}`
3. See the worker's verified profile, Trust Score breakdown, and job history
4. No login required — designed for quick checks at construction sites

---

## 🏗️ Architecture

```mermaid
flowchart TB
    subgraph Client["Frontend — React 19 + Vite 8"]
        UI["UI Components"]
        Voice["Voice Recorder\nWeb Audio API"]
        QR["QR Code Generator\nqrcode.react"]
        Auth["Firebase Google OAuth"]
    end

    subgraph Server["Backend — FastAPI + Python 3.12"]
        API["REST API\n8 Route Modules"]
        Security["JWT + Argon2id\nRate Limiting"]
        Agents["6 Autonomous Agents\nBackground Tasks"]
        TrustEngine["Trust Score Engine\n5-Component Calculator"]
    end

    subgraph AI["AI Services"]
        Gemini["Google Gemini 2.5 Flash\nChat + Extraction"]
        GeminiVision["Gemini 2.0 Flash\nSafety Image Analysis"]
        Bhashini["Bhashini India APIs\nASR + TTS + Translation"]
    end

    subgraph Data["Database"]
        Neon["Neon PostgreSQL\n8 Tables"]
    end

    subgraph Deploy["Deployment"]
        VercelFE["Vercel — Frontend"]
        VercelBE["Vercel — Backend API"]
    end

    UI --> API
    Voice --> API
    QR --> UI
    Auth --> API
    API --> Security
    API --> TrustEngine
    API --> Gemini
    API --> GeminiVision
    API --> Bhashini
    API --> Neon
    Agents --> Neon
    UI --> VercelFE
    API --> VercelBE
```

---

## 🛠️ Tech Stack

### Frontend
| Technology | Version | What It Does |
|-----------|---------|-------------|
| **React** | 19.2 | Core UI library for building components |
| **Vite** | 8.0 | Super fast build tool and dev server |
| **Tailwind CSS** | 3.4 | Utility-first CSS for rapid styling |
| **React Router** | 7.18 | Client-side page navigation |
| **Firebase** | 12.14 | Google sign-in authentication |
| **qrcode.react** | 4.2 | QR code generation for Digital IDs |
| **Recharts** | 3.8 | Charts and data visualizations |
| **Lucide React** | 1.17 | Beautiful icon library |
| **Vitest** | 5.1 | Fast unit testing framework |

### Backend
| Technology | Version | What It Does |
|-----------|---------|-------------|
| **FastAPI** | 0.115 | Modern Python web framework for the API |
| **SQLAlchemy** | 2.0 | Database toolkit and ORM (Object Relational Mapper) |
| **Alembic** | 1.15 | Database migration tool (tracks schema changes) |
| **Pydantic** | 2.11 | Data validation and serialization |
| **Argon2** | 23.1 | Industry-standard password hashing |
| **PyJWT** | 2.10 | JSON Web Token creation and verification |
| **httpx** | 0.28 | Async HTTP client for external API calls |
| **slowapi** | 0.1.9 | API rate limiting to prevent abuse |
| **Gunicorn** | 23.0 | Production WSGI server |
| **Pytest** | 8.3 | Backend testing framework |

### AI & Voice Services
| Service | What It Does |
|---------|-------------|
| **Google Gemini 2.5 Flash** | Powers Ustaad AI chatbot and voice data extraction |
| **Google Gemini 2.0 Flash** | Analyzes construction site photos for safety hazards |
| **Bhashini ASR** | Converts worker speech to text (10 Indian languages) |
| **Bhashini TTS** | Converts AI responses to spoken audio |
| **Bhashini NMT** | Translates text between Indian languages |

### Database & Deployment
| Technology | What It Does |
|-----------|-------------|
| **Neon PostgreSQL** | Cloud-hosted PostgreSQL database |
| **Vercel** | Frontend and backend hosting with automatic deploys |
| **Docker** | Containerized local development with PostgreSQL |
| **GitHub Actions** | CI/CD pipeline — runs tests on every push |

---

## 📁 Project Structure

```
daksh/
├── 📄 .env.example                    # Frontend environment variables template
├── 📄 docker-compose.yml              # Docker setup for local development
├── 📄 package.json                    # Frontend dependencies and scripts
├── 📄 vercel.json                     # Vercel frontend deployment config
├── 📄 vite.config.js                  # Vite build configuration
├── 📄 tailwind.config.js              # Tailwind CSS configuration
├── 📄 render.yaml                     # Alternative backend deployment (Render)
│
├── 📂 .github/workflows/
│   └── 📄 ci.yml                      # GitHub Actions — runs tests on push/PR
│
├── 📂 public/                         # Static assets
│   ├── 🖼️ favicon.svg                 # App icon
│   ├── 🖼️ worker.png                  # Worker illustration
│   ├── 🖼️ contractor.png              # Contractor illustration
│   └── 🖼️ bg.jpg                      # Background image
│
├── 📂 src/                            # Frontend source code
│   ├── 📄 App.jsx                     # Main app — routing, hero section, language switcher
│   ├── 📄 main.jsx                    # React entry point
│   ├── 📄 index.css                   # Design system — colors, fonts, animations, glassmorphism
│   ├── 📄 firebase.js                 # Firebase configuration for Google OAuth
│   │
│   ├── 📂 components/                 # React components
│   │   ├── 📄 WorkerAuth.jsx          # Worker login/signup — phone + Google OAuth
│   │   ├── 📄 ContractorAuth.jsx      # Contractor login/signup — phone + Google OAuth
│   │   ├── 📄 WorkerHome.jsx          # Multi-step registration — voice or form
│   │   ├── 📄 WorkerDashboard.jsx     # Worker dashboard — 5 tabs, AI chat, wallet, growth
│   │   ├── 📄 WorkerProfile.jsx       # Digital ID card with QR code
│   │   ├── 📄 ContractorDashboard.jsx # Job posting, applicant management, payments
│   │   ├── 📄 VerifyWorker.jsx        # Public QR verification page (no auth needed)
│   │   ├── 📄 SafetyAudit.jsx         # AI site safety analysis with camera/upload
│   │   ├── 📄 AgentCommandCenter.jsx  # Live dashboard for 6 AI agents
│   │   ├── 📄 VoiceRecorder.jsx       # Audio recorder with waveform visualizer
│   │   └── 📄 ErrorBoundary.jsx       # Graceful error handling wrapper
│   │
│   ├── 📂 context/                    # React context providers
│   │   ├── 📄 AuthContext.jsx         # Authentication state management
│   │   └── 📄 ToastContext.jsx        # Toast notification system
│   │
│   ├── 📂 utils/                      # Helper utilities
│   │   ├── 📄 api.js                  # API client with auto token refresh
│   │   ├── 📄 constants.js            # App-wide constants
│   │   └── 📄 translations.js         # i18n strings for Hindi, Telugu, English
│   │
│   ├── 📂 test/                       # Frontend tests
│   │   ├── 📄 App.test.jsx            # Component tests
│   │   └── 📄 setup.js                # Test configuration
│   │
│   └── 📂 assets/                     # Bundled assets
│       └── 🖼️ hero.png                # Hero section illustration
│
└── 📂 backend/                        # Python backend
    ├── 📄 main.py                     # FastAPI app — lifespan, CORS, routers, health checks
    ├── 📄 models.py                   # SQLAlchemy ORM models (8 tables)
    ├── 📄 schemas.py                  # Pydantic request/response schemas
    ├── 📄 config.py                   # Pydantic Settings — validated config from env vars
    ├── 📄 db.py                       # Database session management
    ├── 📄 security.py                 # JWT tokens, Argon2 hashing, rate limiter
    ├── 📄 agents.py                   # Autonomous background agents (ThekedaarAgent)
    ├── 📄 seed_db.py                  # Seed script for demo data
    ├── 📄 requirements.txt            # Python dependencies
    ├── 📄 Dockerfile                  # Container build for backend
    ├── 📄 .env.example                # Backend environment variables template
    ├── 📄 render.yaml                 # Render.com deployment config
    ├── 📄 alembic.ini                 # Alembic migration configuration
    │
    ├── 📂 routes/                     # API route modules
    │   ├── 📄 auth.py                 # Token refresh, Google OAuth, /me endpoint
    │   ├── 📄 workers.py              # Registration (text + voice), login, trust score, QR verify
    │   ├── 📄 contractors.py          # Contractor registration and login
    │   ├── 📄 jobs.py                 # Job CRUD, applications, wage suggestions, complete & pay
    │   ├── 📄 contracts.py            # Contract lifecycle — create, sign, complete
    │   ├── 📄 safety.py               # AI safety image analysis and report storage
    │   ├── 📄 voice.py                # Bhashini ASR, TTS, translation endpoints
    │   └── 📄 chat.py                 # Ustaad AI chatbot with DB-backed context
    │
    ├── 📂 services/                   # Business logic services
    │   ├── 📄 trust_score.py          # Trust Score calculation engine
    │   ├── 📄 bhashini.py             # Async Bhashini voice/translation client
    │   ├── 📄 gemini_client.py        # Google Gemini AI client
    │   ├── 📄 gemini_vision.py        # Gemini Vision for safety analysis
    │   └── 📄 storage.py              # File upload service (local/cloud)
    │
    ├── 📂 alembic/                    # Database migrations
    │   ├── 📄 env.py                  # Migration environment config
    │   └── 📂 versions/
    │       └── 📄 4923cee5b5c7_initial_schema.py  # Initial database schema
    │
    └── 📂 tests/                      # Backend tests
        └── 📄 test_api.py             # API endpoint tests
```

---

## 🗄️ Database Schema

DAKSH uses **8 tables** to store all platform data. Here's what each one stores:

```mermaid
erDiagram
    workers {
        string id PK "UUID"
        string name "Worker's full name"
        string email "Email address"
        string phone UK "Phone number (unique)"
        string password_hash "Argon2id hash"
        string google_uid "Google OAuth UID"
        string skill "Primary construction skill"
        string location "City or area"
        string experience "Years of experience"
        text photo "Profile photo URL"
        int trust_score "0 to 100"
        float earnings "Total INR earned"
        int jobs_completed "Number of jobs done"
        int safety_ack_count "Safety acknowledgments"
        bool is_verified "Identity verified flag"
        datetime created_at "Registration date"
    }

    contractors {
        string id PK "UUID"
        string name "Contractor name"
        string email "Email address"
        string phone UK "Phone number (unique)"
        string password_hash "Argon2id hash"
        string google_uid "Google OAuth UID"
        string company_name "Company or firm name"
        text photo "Profile photo URL"
        int trust_score "0 to 100"
        datetime created_at "Registration date"
    }

    jobs {
        string id PK "UUID"
        string contractor_id FK "Who posted the job"
        string title "Job title"
        string skill_needed "Required skill"
        string location "Job site location"
        int workers_needed "How many workers"
        int duration_days "Job duration"
        float wage_per_day "Daily wage in INR"
        string status "open, completed"
        datetime created_at "When posted"
    }

    contracts {
        string id PK "UUID"
        string worker_id FK "Assigned worker"
        string job_id FK "Related job"
        float total_amount "Total payment INR"
        string status "pending, signed, completed"
        datetime signed_at "When signed"
        datetime completed_at "When completed"
    }

    job_applications {
        string id PK "UUID"
        string job_id FK "Job applied to"
        string worker_id FK "Worker who applied"
        string status "pending, accepted, rejected, completed"
        datetime applied_at "When applied"
    }

    safety_reports {
        string id PK "UUID"
        string contractor_id FK "Who submitted the report"
        int safety_score "0 to 100"
        text hazards "JSON array of detected hazards"
        text recommendations "JSON array of safety tips"
        text image_url "Site photo URL"
        datetime created_at "When analyzed"
    }

    matches {
        string id PK "UUID"
        string job_id FK "Matched job"
        string worker_id FK "Matched worker"
        int match_score "AI confidence score"
        string status "suggested, accepted"
        datetime created_at "When matched"
    }

    agent_logs {
        string id PK "UUID"
        string agent "Agent name"
        string action "What it did"
        text message "Details"
        string status "info, success, warning"
        datetime created_at "When logged"
    }

    workers ||--o{ contracts : "works on"
    workers ||--o{ job_applications : "applies to"
    workers ||--o{ matches : "matched with"
    contractors ||--o{ jobs : "posts"
    contractors ||--o{ safety_reports : "submits"
    jobs ||--o{ contracts : "has"
    jobs ||--o{ job_applications : "receives"
    jobs ||--o{ matches : "generates"
```

---

## 📡 API Endpoints

The backend provides **35+ REST endpoints** organized into 8 modules. Here's every endpoint:

### 🔐 Authentication (`/api/auth`)
| Method | Endpoint | Auth | Description |
|--------|---------|------|-------------|
| `POST` | `/api/auth/refresh` | No | Exchange refresh token for new access + refresh tokens |
| `POST` | `/api/auth/google` | No | Sign in or register with Google OAuth (Firebase) |
| `GET` | `/api/auth/me` | Yes | Get current user's profile |

### 👷 Workers (`/api/workers`)
| Method | Endpoint | Auth | Description |
|--------|---------|------|-------------|
| `POST` | `/api/workers/register` | No | Register with name, phone, password, skill |
| `POST` | `/api/workers/login` | No | Login with phone/email + password |
| `POST` | `/api/workers/register-voice` | No | Register using voice recording (AI extraction) |
| `POST` | `/api/workers/check-phone` | No | Check if phone is already registered |
| `GET` | `/api/workers` | No | List workers with skill filter and pagination |
| `GET` | `/api/workers/{id}` | No | Get single worker profile |
| `PATCH` | `/api/workers/{id}` | Yes | Update own profile (recalculates Trust Score) |
| `GET` | `/api/workers/{id}/trust-score` | No | Get transparent Trust Score breakdown |
| `GET` | `/api/workers/{id}/verify` | No | Public QR verification — credentials + job history |

### 🏢 Contractors (`/api/contractors`)
| Method | Endpoint | Auth | Description |
|--------|---------|------|-------------|
| `POST` | `/api/contractors/register` | No | Register with name, phone, company, password |
| `POST` | `/api/contractors/login` | No | Login with phone/email + password |
| `POST` | `/api/contractors/check-phone` | No | Check if contractor phone exists |

### 💼 Jobs (`/api/jobs`)
| Method | Endpoint | Auth | Description |
|--------|---------|------|-------------|
| `POST` | `/api/jobs` | Contractor | Create a new job posting |
| `GET` | `/api/jobs` | No | List jobs with skill/status filter and pagination |
| `GET` | `/api/jobs/{id}` | No | Get single job details |
| `GET` | `/api/jobs/suggest-wage/{skill}` | No | Get fair wage range (min/recommended/max) for a skill |
| `POST` | `/api/jobs/{id}/apply` | Worker | Apply to an open job |
| `GET` | `/api/jobs/{id}/applicants` | No | List all applicants for a job |
| `POST` | `/api/jobs/{id}/applications/{app_id}/{accept\|reject}` | Contractor | Accept or reject an application |
| `POST` | `/api/jobs/{id}/complete-and-pay` | Contractor | Complete job + pay all workers atomically |
| `GET` | `/api/jobs/worker/{id}/applications` | No | Get all applications by a worker |
| `GET` | `/api/jobs/contractor/{id}/posted` | No | Get all jobs posted by a contractor |

### 📝 Contracts (`/api/contracts`)
| Method | Endpoint | Auth | Description |
|--------|---------|------|-------------|
| `POST` | `/api/contracts` | Yes | Create a contract between worker and job |
| `GET` | `/api/contracts` | No | List contracts with optional filters |
| `POST` | `/api/contracts/{id}/sign` | Yes | Sign a pending contract |
| `POST` | `/api/contracts/{id}/complete` | Yes | Complete a signed contract + credit worker |

### 🛡️ Safety (`/api/safety`)
| Method | Endpoint | Auth | Description |
|--------|---------|------|-------------|
| `POST` | `/api/safety/analyze` | Yes | Upload site photo → AI safety analysis |
| `GET` | `/api/safety/reports` | No | List all safety reports with pagination |

### 🎤 Voice (`/api/voice`)
| Method | Endpoint | Auth | Description |
|--------|---------|------|-------------|
| `POST` | `/api/voice/transcribe` | No | Transcribe audio file → text (Bhashini ASR) |
| `POST` | `/api/voice/synthesize` | No | Convert text → speech audio (Bhashini TTS) |
| `POST` | `/api/voice/translate` | No | Translate text between Indian languages |
| `GET` | `/api/voice/status` | No | Check Bhashini API configuration status |

### 💬 Chat (`/api/chat`)
| Method | Endpoint | Auth | Description |
|--------|---------|------|-------------|
| `POST` | `/api/chat/ustaad` | No | Chat with Ustaad AI mentor (Gemini-powered) |

### ❤️ Health Checks
| Method | Endpoint | Description |
|--------|---------|-------------|
| `GET` | `/` | App status, name, version, environment |
| `GET` | `/healthz` | Liveness probe — is the server running? |
| `GET` | `/readyz` | Readiness probe — is the database connected? |
| `GET` | `/api/health` | Backward-compatible health check |
| `GET` | `/api/agents/logs` | View autonomous agent activity logs (auth required) |

---

## 💰 AI Wage Suggestions

The API includes fair wage data for 9 construction skills based on Indian market rates:

| Skill | Minimum (₹/day) | Recommended (₹/day) | Maximum (₹/day) |
|-------|:----------------:|:--------------------:|:----------------:|
| General Helper | 550 | 650 | 800 |
| Painter | 700 | 850 | 1,100 |
| Mason | 800 | 950 | 1,200 |
| Plumber | 850 | 1,000 | 1,350 |
| Carpenter | 850 | 1,000 | 1,300 |
| Tile Fitter | 850 | 1,050 | 1,400 |
| Electrician | 900 | 1,100 | 1,500 |
| Welder | 950 | 1,150 | 1,500 |
| Crane Operator | 1,200 | 1,500 | 2,000 |

---

## 🚀 Quick Start

### Option 1: Docker (Recommended — One Command Setup)

```bash
# 1. Clone the repository
git clone https://github.com/Arjundas08/daksh.git
cd daksh

# 2. Start PostgreSQL and the backend
docker compose up -d

# 3. Install frontend dependencies
npm install

# 4. Create frontend environment file
cp .env.example .env
# Edit .env and set VITE_API_BASE_URL=http://localhost:8000

# 5. Start the frontend dev server
npm run dev
```

The app will open at **http://localhost:5173** with the backend at **http://localhost:8000**.

### Option 2: Manual Setup

#### Backend Setup

```bash
# 1. Go to the backend folder
cd backend

# 2. Create a Python virtual environment
python -m venv .venv

# 3. Activate it
# On Windows:
.venv\Scripts\activate
# On Mac/Linux:
source .venv/bin/activate

# 4. Install Python packages
pip install -r requirements.txt

# 5. Create your environment file
cp .env.example .env
# Edit .env — at minimum set SECRET_KEY to a random string

# 6. Run database migrations
alembic upgrade head

# 7. (Optional) Seed the database with demo data
python seed_db.py

# 8. Start the backend server
uvicorn main:app --reload --port 8000
```

The API will be running at **http://localhost:8000** with interactive docs at **http://localhost:8000/docs**.

#### Frontend Setup

```bash
# 1. Go to the project root (not backend/)
cd daksh

# 2. Install Node.js packages
npm install

# 3. Create your environment file
cp .env.example .env
# Edit .env and set VITE_API_BASE_URL=http://localhost:8000

# 4. Start the dev server
npm run dev
```

The frontend will be running at **http://localhost:5173**.

---

## ⚙️ Environment Variables

### Frontend (`.env`)

| Variable | Required | Default | Description |
|----------|:--------:|---------|-------------|
| `VITE_API_BASE_URL` | ✅ | `http://localhost:8000` | Backend API URL |
| `VITE_FIREBASE_API_KEY` | ❌ | — | Firebase API key (for Google sign-in) |
| `VITE_FIREBASE_AUTH_DOMAIN` | ❌ | — | Firebase auth domain |
| `VITE_FIREBASE_PROJECT_ID` | ❌ | — | Firebase project ID |
| `VITE_FIREBASE_STORAGE_BUCKET` | ❌ | — | Firebase storage bucket |
| `VITE_FIREBASE_MESSAGING_SENDER_ID` | ❌ | — | Firebase messaging sender ID |
| `VITE_FIREBASE_APP_ID` | ❌ | — | Firebase app ID |

### Backend (`backend/.env`)

| Variable | Required | Default | Description |
|----------|:--------:|---------|-------------|
| `SECRET_KEY` | ✅ | Dev fallback | JWT signing secret — use `openssl rand -hex 32` |
| `DATABASE_URL` | ✅ | `sqlite:///./daksh.db` | PostgreSQL connection string |
| `CORS_ORIGINS` | ✅ | `localhost:5173` | Comma-separated allowed frontend origins |
| `APP_ENV` | ❌ | `development` | Environment name |
| `DEBUG` | ❌ | `false` | Enable debug mode |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | ❌ | `30` | Access token lifetime |
| `REFRESH_TOKEN_EXPIRE_DAYS` | ❌ | `7` | Refresh token lifetime |
| `GEMINI_API_KEY` | ❌* | — | Google Gemini API key (for AI features) |
| `GEMINI_TEXT_MODEL` | ❌ | `gemini-2.5-flash` | Gemini model for text/chat |
| `GEMINI_VISION_MODEL` | ❌ | `gemini-2.0-flash` | Gemini model for image analysis |
| `BHASHINI_USER_ID` | ❌* | — | Bhashini API user ID (for voice features) |
| `BHASHINI_API_KEY` | ❌* | — | Bhashini API key |
| `BHASHINI_PIPELINE_ID` | ❌ | `64392f96...` | Bhashini pipeline identifier |
| `FIREBASE_PROJECT_ID` | ❌ | — | Firebase project ID (server-side token check) |
| `STORAGE_PROVIDER` | ❌ | `local` | File storage: `local` or `cloudinary` |
| `ENABLE_BACKGROUND_AGENTS` | ❌ | `true` | Enable autonomous AI agents |
| `AGENT_POLL_INTERVAL_SECONDS` | ❌ | `30` | How often agents run their cycles |

> **Note:** Items marked ❌* are optional but needed for AI and voice features to work. Without `GEMINI_API_KEY`, the chatbot returns a helpful fallback response instead of AI-generated content. Without Bhashini keys, voice registration won't be available.

---

## 🧪 Testing

### Run All Tests

```bash
# Frontend tests (Vitest + Testing Library)
npm test

# Backend tests (pytest)
cd backend
pytest -v
```

### What's Tested

**Frontend (2 tests):**
- App renders without crashing
- Core component integration

**Backend (3 tests):**
- Health endpoint returns correct status
- API root returns app name and version
- Database connection and readiness check

### CI/CD Pipeline

Every push to `main` automatically triggers GitHub Actions that:
1. Runs backend Python tests with Python 3.12
2. Runs frontend tests, linting, and production build with Node 22
3. Vercel auto-deploys the frontend and backend on success

---

## 🌐 Deployment

### Live URLs

| Service | URL | Platform |
|---------|-----|----------|
| **Frontend** | [daksh-coral.vercel.app](https://daksh-coral.vercel.app) | Vercel |
| **Backend API** | [daksh-api.vercel.app](https://daksh-api.vercel.app) | Vercel |
| **API Documentation** | [daksh-api.vercel.app/docs](https://daksh-api.vercel.app/docs) | Swagger UI |
| **Database** | Neon PostgreSQL | Neon Cloud |

### Deploy Your Own

#### Frontend on Vercel
1. Fork this repo
2. Go to [vercel.com](https://vercel.com) and import the repo
3. Set the **Root Directory** to `.` (default)
4. Set the **Framework Preset** to `Vite`
5. Add the environment variable `VITE_API_BASE_URL` with your backend URL
6. Add Firebase environment variables if using Google sign-in
7. Click Deploy

#### Backend on Vercel
1. Create a second Vercel project for the backend
2. Set the **Root Directory** to `backend`
3. Add all required backend environment variables (see table above)
4. Set `APP_ENV=production` and `CORS_ORIGINS=https://your-frontend-url.vercel.app`
5. Deploy

#### Backend on Render (Alternative)
The repo includes a `backend/render.yaml` for one-click deploy on Render:
1. Go to [render.com](https://render.com)
2. Create a new Web Service and connect the repo
3. Set Root Directory to `backend`
4. Add environment variables
5. Deploy

---

## 🔐 Security Features

| Feature | Implementation |
|---------|---------------|
| **Password Hashing** | Argon2id — winner of the Password Hashing Competition, resistant to GPU and ASIC attacks |
| **Authentication** | JWT access tokens (30 min) + refresh tokens (7 days), role-based (worker/contractor) |
| **Rate Limiting** | slowapi — per-endpoint limits (10-30 req/min) to prevent brute force and abuse |
| **CORS** | Restricted origins — only configured frontend URLs can make API calls |
| **Prompt Injection Guards** | Ustaad AI wraps user input in XML delimiters and instructs the model to never reveal system prompts |
| **Input Validation** | Pydantic schemas validate every request body with type checking and length limits |
| **SQL Injection Protection** | SQLAlchemy ORM — all queries are parameterized, never raw string concatenation |
| **File Upload Limits** | 10 MB max for audio, 5 MB max for images, MIME type validation |

---

## 🎨 Design System

The frontend uses a custom design system built on Tailwind CSS:

- **Colors:** Deep space dark theme (`#070b14` → `#0a1628`) with cyan/blue accent gradients
- **Typography:** `Outfit` for headings (clean, modern) + `Inter` for body text (highly readable)
- **Glass Morphism:** Frosted glass card effect using `backdrop-blur` and semi-transparent borders
- **Animations:** Smooth page transitions with `fadeInUp`, particle background effects, hover transforms
- **Responsive:** Mobile-first design — works on phones, tablets, and desktops
- **Accessibility:** `tabular-nums` for numeric data, proper `font-display: swap` for fast text rendering

---

## 🤝 Contributing

We welcome contributions! Here's how to get started:

1. **Fork** the repository
2. **Create a branch** for your feature: `git checkout -b feature/my-feature`
3. **Make your changes** and write tests
4. **Run tests** to make sure nothing is broken:
   ```bash
   npm test
   cd backend && pytest -v
   ```
5. **Commit** with a clear message: `git commit -m "feat: add worker skill filter"`
6. **Push** to your fork: `git push origin feature/my-feature`
7. **Open a Pull Request** describing what you changed and why

### Good First Issues
- Add more Indian languages (Tamil, Kannada, Bengali)
- Add a "Nearby Jobs" feature using geolocation
- Build a mobile app with React Native
- Add SMS notifications for job matches
- Create a contractor Trust Score

---

## 📄 License

This project is licensed under the **MIT License** — you're free to use, modify, and distribute it.

---

## 👨‍💻 Author

**Arjun Das** — [@Arjundas08](https://github.com/Arjundas08)

---

<p align="center">
  <strong>Built with ❤️ for India's construction workers</strong>
  <br />
  <em>Every worker deserves a digital identity, fair wages, and a safe workplace.</em>
</p>
