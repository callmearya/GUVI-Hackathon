# ArogyaSathi – Mental Health AI Therapy Companion

A fully open-source, India-aware mental health assistant that combines empathetic AI support with CBT-aligned coping tools, wellness planning, and real-time crisis detection.

## Platform Overview

- **Backend**: Flask API with encrypted sessions, Argon2 password hashing, PostgreSQL (field-level encryption), and Redis-backed task queue hooks.
- **AI layer**: Claude 3 (Sonnet by default) conversational engine accessed through curated prompts and on-device fallback for offline development.
- **Safety**: Real-time crisis detector with <30s SLA, automated escalation payloads, and emergency contact library for Indian helplines.
- **Frontend**: React (Vite) single-page app with secure auth, CBT-guided chat UI, mood journal, meditation hub, and adaptive wellness plans.
- **Data privacy**: No social media integrations, encrypted at rest columns, minimal telemetry, and user-controlled session lifetimes (60 minutes max).

## Quick Start (Docker)

```bash
cp backend/.env.example backend/.env
# populate CLAUDE_API_KEY with your key for production conversations

docker-compose up --build
```

Services:
- API at `http://localhost:8000`
- Web client at `http://localhost:5173`
- PostgreSQL on `localhost:5432`
- Redis on `localhost:6379`

Run `flask db upgrade` inside the backend container after generating migrations to set up tables.

## Local Development

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
flask --app app run --debug
```

Environment variables (`backend/.env`):
- `FLASK_SECRET_KEY`, `SESSION_ENCRYPTION_KEY`, `DATA_ENCRYPTION_KEY`: Fernet-compatible secrets for cookie + column encryption.
- `DATABASE_URL`: PostgreSQL DSN (`postgresql+psycopg2://user:pass@host/db`).
- `CLAUDE_API_KEY`: Required for live conversations via Claude 3; leave empty to use safe fallback responses in development.
- `CRISIS_ESCALATION_WEBHOOK` / `CRISIS_ESCALATION_EMAIL`: Optional escalation hooks for on-call clinicians.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The Vite dev server proxies `http://localhost:8000/api` automatically.

## Key Features

- **Therapy chat**: CBT-informed prompts, multilingual support, 60-minute session TTL enforcement, and encrypted transcript storage.
- **Crisis guardrails**: Sentiment + keyword detector with escalation logging and Indian helpline surfacing.
- **Mood tracking**: Day-level journaling, intensity slider, and trend visualisation.
- **Wellness plans**: Auto-generated micro-goals refreshed from mood data, plus user feedback loop.
- **Meditation hub**: Curated breathing + mindfulness tracks with localisation support.

## Testing

Unit tests live under `backend/tests`. Run via:

```bash
cd backend
pytest
```

Cypress (or Playwright) can be added under `frontend/tests` for E2E coverage; sample suites stubbed in roadmap.

## Roadmap

1. Fine-tune distress classifier with multilingual Indian datasets (`hin`, `tam`, `ben`).
2. Integrate human-in-the-loop review dashboard for crisis follow-up.
3. Expand meditation library with community-contributed open audio.
4. Publish IaC manifests (Kubernetes/Helm) for self-hosted deployments compliant with DPDP Act.

## Licensing

Released under the **AGPL-3.0** license. Contributions welcome via pull requests with DCO sign-off.
