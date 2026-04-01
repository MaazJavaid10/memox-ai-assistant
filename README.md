# Memox AI Sales Assistant (Free + Open Source)

Monorepo POC for the Memox technical task:
- `backend`: Django + DRF + Channels API/WebSocket
- `frontend`: Next.js + TypeScript chat widget + admin page
- `docs/sample-data`: realistic container sales documents

## Prerequisites
- Python 3.13+
- Node.js 22+
- Ollama installed locally

## Backend Setup
```bash
cd backend
py -m venv .venv
.\.venv\Scripts\python -m pip install django djangorestframework channels numpy ollama
.\.venv\Scripts\python manage.py migrate
.\.venv\Scripts\python manage.py seed_documents
.\.venv\Scripts\python manage.py runserver
```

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

## Ollama
Pull a lightweight model before chatting:
```bash
ollama pull llama3.2:3b
```
If Ollama is unavailable, backend falls back to deterministic sales-safe responses.
