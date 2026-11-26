# Adaptive AI-Driven Social Engineering Simulation

A defensive, authorized security-awareness platform for running adaptive phishing simulations within an organization. AegisPhish combines a FastAPI backend, React/Vite dashboard, Redis-backed workers, AI-assisted scenario generation, and email/SMS/voice delivery integrations.

> **Use responsibly:** This project is intended only for controlled, authorized awareness training. Do not target employees or organizations without explicit approval.

## Implemented features

- Company registration and JWT authentication with user and administrator roles
- Authorized employee CSV submission and validation
- Admin approval, rejection, and revision workflows
- Email and SMS simulation executions
- Assessment and adaptive simulation modes
- Qwen-compatible local content generation with Groq fallback
- Cold-start employee vulnerability and training recommendations
- Email open, link, report, training, and submission tracking
- IMAP reply tracking
- Internal SMS simulation and TextBee Android gateway integration
- Redis/RQ execution queues and dedicated workers
- Real-time event publishing through Socket.IO
- Employee profiles, vulnerability indicators, and analytics
- Local Kokoro-based VoiceTTS utilities

## Architecture

- **Frontend:** React 19, TypeScript, Vite, Tailwind CSS
- **Backend:** FastAPI, SQLAlchemy, SQLite, JWT
- **Jobs:** Redis 7 and RQ
- **AI:** Qwen-compatible model endpoint, Groq fallback, and cold-start recommender
- **Integrations:** SMTP, IMAP, TextBee, Socket.IO, and VoiceTTS

```text
frontend/  React and TypeScript dashboard
backend/
  auth/           Authentication and database setup
  Employees/      Employee records, reports, and analytics
  Requests/       Authorized employee CSV submissions
  Executions/     Execution lifecycle and behavior events
  Email/          Email tracking and delivery
  SMS/            Internal SMS simulations
  TextBee/        Android gateway SMS integration
  Jobs/           Redis/RQ queues and workers
  Models/         AI generation and recommendation
  VoiceTTS/       Local voice generation
  API/            Socket.IO integration
```

## Workflow

1. A company user registers and uploads an authorized employee CSV.
2. An administrator approves, rejects, or requests revisions.
3. The administrator launches an email or SMS execution.
4. Redis/RQ workers generate and deliver the simulation.
5. The system records opens, clicks, reports, replies, submissions, and SMS behavior.
6. Users review employee profiles, risk indicators, and analytics.

## Quick start with Docker

Prerequisites:

- Docker with Docker Compose
- A `.env` file in the repository root

```bash
cp .env.example .env
docker compose up -d redis
docker compose up -d backend frontend control-worker email-worker
```

Open:

- Frontend: http://localhost:5173
- API documentation: http://localhost:8000/docs

Stop the stack:

```bash
docker compose down
```

## Local setup

### Backend

Python 3.12 is recommended.

```bash
python -m venv .venv
.venv/Scripts/activate       # Windows
# source .venv/bin/activate  # Linux/macOS

pip install -r requirements.txt
uvicorn backend.app:app --host 127.0.0.1 --port 8000 --reload
```

Start Redis separately, then run the workers:

```bash
python -m backend.Jobs.worker simulation-control
python -m backend.Jobs.worker emails
```

Multiple email workers can be started with:

```bash
docker compose up -d --scale email-worker=10
```

### Frontend

```bash
cd frontend
npm ci
npm run dev
npm run build
```

Vite proxies `/api` to `http://localhost:8000`. Set `VITE_API_PROXY_TARGET` to use another backend during development, or set `VITE_API_URL` for an explicit API origin.

## Configuration

Important settings are configured through environment variables:

| Area | Variables |
|---|---|
| Authentication | `SECRET_KEY` |
| Queue | `REDIS_URL` |
| AI | `AI_PROVIDER`, `QWEN_API_URL`, `QWEN_MODEL`, `GROQ_API_KEY`, `GROQ_FALLBACK` |
| Email | `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SENDER_EMAIL`, `APPROVED_RECIPIENTS` |
| Reply tracking | `IMAP_HOST`, `IMAP_PORT`, `IMAP_USERNAME`, `IMAP_PASSWORD`, `IMAP_MAILBOXES` |
| TextBee SMS | `TEXTBEE_API_KEY`, `TEXTBEE_DEVICE_ID`, `TEXTBEE_WEBHOOK_SECRET` |
| Public URLs | `BACKEND_BASE_URL` |

See:

- [Root environment template](.env.example)
- [Backend environment template](backend/.env.example)
- [TextBee setup](backend/TextBee/README.md)
- [VoiceTTS setup](backend/VoiceTTS/README.md)
- [Qwen fine-tuning](backend/Models/Qwen/README.md)

## API verification

The repository includes an isolated API audit that exercises all declared HTTP routes using a temporary SQLite database. External systems are mocked or guarded.

```powershell
uv python install 3.12
uv venv --python 3.12 backend\.venv-api
uv pip install --python backend\.venv-api\Scripts\python.exe -r requirements.txt
.\backend\.venv-api\Scripts\python.exe -u -m backend.api_check
```

See [`backend/API_AUDIT.md`](backend/API_AUDIT.md) for the endpoint catalog, verification results, and live integration requirements.

## Reports

The repository includes LaTeX source and PDF documentation:

- [`Adaptive_AI_Social_Engineering_Report_Latex.tex`](Adaptive_AI_Social_Engineering_Report_Latex.tex)
- [`An Adaptive AI-Driven Social-Engineering Simulation Framework.pdf`](An%20Adaptive%20AI‑Driven%20Social‑Engineering%20Simulation%20Framework.pdf)
- [`Latest_Adaptive AI-Powered Social Engineering Simulation.pdf`](Latest_Adaptive%20AI-Powered%20Social%20Engineering%20Simulation.pdf)

## License

MIT License. See [`LICENSE`](LICENSE).
