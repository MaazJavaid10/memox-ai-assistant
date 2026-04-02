# Memox AI Sales Assistant

Monorepo POC for the Memox technical task:
- `backend`: Django + DRF + Channels API/WebSocket
- `frontend`: Next.js + TypeScript chat widget + admin page
- `docs/sample-data`: realistic container sales documents

## Prerequisites
- Python 3.13+
- Node.js 22+
- **Azure OpenAI** (recommended): deployment + API key in `backend/.env` (see below)
- **Ollama** (optional fallback): local model if Azure is not configured

## Backend Setup
```bash
cd backend
py -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env
# Edit .env: set AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_KEY, AZURE_OPENAI_DEPLOYMENT, AZURE_OPENAI_API_VERSION
.\.venv\Scripts\python manage.py migrate
.\.venv\Scripts\python manage.py seed_documents
.\.venv\Scripts\python manage.py runserver
```

Chat generation order: **Azure OpenAI** (if `AZURE_OPENAI_API_KEY` is set) → **Ollama** → short offline fallback message.

**Never commit `backend/.env` or paste API keys into the repo.** If a key was exposed, rotate it in Azure.

With `DEBUG=True`, the API allows cross-origin requests from any dev URL (fixes admin “Save” when Next.js runs on `localhost`, `127.0.0.1`, or a LAN IP like `192.168.x.x`).

## Frontend Setup
```bash
cd frontend
npm install
set NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
set NEXT_PUBLIC_WS_URL=ws://127.0.0.1:8000
npm run dev
```

Open:
- `http://localhost:3000` chat widget
- `http://localhost:3000/admin` document admin screen

## Required API Endpoints
- `GET/POST /api/documents/`
- `POST /api/documents/<id>/ingest/`
- `GET /api/documents/<id>/chunks/`
- `POST /api/ai/chat/`
- `GET /api/ai/chat/history/<lead_id>/`
- `WS /ws/chat/<lead_id>/`

## Tests
```bash
cd backend
.\.venv\Scripts\python manage.py test
```

## Azure OpenAI (chat)

Set these in `backend/.env` (see `backend/.env.example`):

- `AZURE_OPENAI_ENDPOINT` — e.g. `https://your-resource.openai.azure.com`
- `AZURE_OPENAI_API_KEY`
- `AZURE_OPENAI_DEPLOYMENT` — deployment name (e.g. `gpt-5.4`)
- `AZURE_OPENAI_API_VERSION` — e.g. `2025-01-01-preview`

The backend calls the chat completions API for the deployment you configure.

## Ollama (optional fallback)

If Azure is not configured or fails:

```bash
ollama pull llama3.2:3b
```
