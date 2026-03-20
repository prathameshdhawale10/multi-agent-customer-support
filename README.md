# Multi-Agent Customer Support System + HITL Knowledge Base Updater

A production-style demo combining a **3-agent support pipeline** with a **human-in-the-loop knowledge base updater** — built with LangGraph, FAISS, FastAPI, and React.

## Architecture

```
┌───────────────────────────────────────────────────────────────┐
│                        React Frontend                         │
│   Chat UI  ·  Review Dashboard  ·  Knowledge Base Panel       │
└──────────────────────────┬────────────────────────────────────┘
                           │  REST API
┌──────────────────────────▼────────────────────────────────────┐
│                     FastAPI Backend                            │
│                                                               │
│  ┌─────────────────── LangGraph Pipeline ──────────────────┐  │
│  │                                                         │  │
│  │  ┌──────────┐    ┌─────────────┐    ┌──────────────┐    │  │
│  │  │  Triage  │───▶│ Specialist  │───▶│  Escalation  │    │  │
│  │  │  Agent   │    │   Agent     │    │    Agent     │    │  │
│  │  └──────────┘    └──────┬──────┘    └──────┬───────┘    │  │
│  │   classifies       uses RAG           checks confidence │  │
│  └─────────────────────────┼──────────────────┼────────────┘  │
│                            │                  │               │
│  ┌─────────────────────────▼──────┐  ┌───────▼────────────┐  │
│  │    FAISS Vector Store          │  │  Human Review Queue │  │
│  │    + Sentence Transformers     │  │  (HITL approvals)   │  │
│  └─────────────────────────▲──────┘  └────────────────────┘  │
│                            │                                  │
│  ┌─────────────────────────┴──────────────────────────────┐  │
│  │           Drift Monitor (background task)               │  │
│  │   Watches knowledge docs · detects changes · queues     │  │
│  │   updates for human approval before re-ingestion        │  │
│  └─────────────────────────────────────────────────────────┘  │
└───────────────────────────────────────────────────────────────┘
```

## Features

### Multi-Agent Pipeline (Project 1)
- **Triage Agent** — LLM-based classification of tickets into billing / technical / general
- **Specialist Agent** — Category-filtered RAG retrieval from FAISS, context-aware responses
- **Escalation Agent** — Confidence scoring (LLM eval + RAG similarity), auto-escalation to humans
- **LangGraph** orchestration with typed state, clean handoffs between agents
- **Session memory** — conversation history maintained per session

### HITL Knowledge Base Updater (Project 3)
- **Drift Monitor** — background task that periodically scans source documents for changes
- **Content hashing** — SHA-256 fingerprints detect modifications, additions, and deletions
- **Review queue** — flagged changes require human approval before re-ingestion
- **Approve / Reject UI** — reviewers can add notes, approved changes auto-ingest into FAISS

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Agent orchestration | LangGraph |
| LLM | Claude API (Anthropic) or Ollama |
| Embeddings | sentence-transformers (`all-MiniLM-L6-v2`) |
| Vector store | FAISS (inner product similarity) |
| Backend | FastAPI + uvicorn |
| Frontend | React 19 + TypeScript + Tailwind CSS + Vite |

## Quick Start

### 1. Clone & configure

```bash
cp .env.example .env
# Edit .env — set ANTHROPIC_API_KEY or switch to ollama
```

### 2. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Start the server (from repo root)
cd ..
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

On first startup the server will:
- Auto-ingest the sample knowledge base from `backend/data/knowledge/`
- Start the background drift monitor

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

## API Endpoints

### Chat
| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/chat` | Send a message through the agent pipeline |
| GET | `/api/chat/sessions/{id}` | Retrieve session history |
| DELETE | `/api/chat/sessions/{id}` | Clear a session |

### Knowledge Base
| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/knowledge/status` | Vector store stats |
| POST | `/api/knowledge/ingest` | Re-ingest all documents |
| POST | `/api/knowledge/ingest/{filename}` | Re-ingest a single file |
| POST | `/api/knowledge/upload` | Upload a new document |

### Review (HITL)
| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/review/pending` | List pending reviews |
| GET | `/api/review/all` | List all reviews |
| GET | `/api/review/{id}` | Get a single review |
| POST | `/api/review/{id}/action` | Approve or reject |
| POST | `/api/review/scan` | Trigger a manual drift scan |

### Health
| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Server health + vector count |

## Project Structure

```
├── backend/
│   ├── agents/
│   │   ├── triage.py          # Message classification
│   │   ├── specialist.py      # RAG-powered responses
│   │   ├── escalation.py      # Confidence evaluation
│   │   └── graph.py           # LangGraph workflow
│   ├── knowledge/
│   │   ├── vector_store.py    # FAISS wrapper
│   │   ├── rag.py             # Chunking + retrieval
│   │   └── monitor.py         # Drift detection
│   ├── api/
│   │   ├── chat.py            # Chat endpoints
│   │   ├── knowledge.py       # KB management
│   │   └── review.py          # HITL review
│   ├── models/schemas.py      # Pydantic models
│   ├── config.py              # Settings + LLM factory
│   ├── main.py                # FastAPI app
│   └── data/knowledge/        # Sample KB docs
├── frontend/
│   └── src/
│       ├── components/        # React UI components
│       ├── api/client.ts      # API client
│       └── types/index.ts     # TypeScript types
├── .env.example
└── README.md
```

## Extending

- **Add new categories**: Update the `TicketCategory` enum and add corresponding KB docs
- **Swap LLM**: Set `LLM_PROVIDER=ollama` in `.env` and run a local model
- **Persistent sessions**: Replace the in-memory `_sessions` dict with Redis
- **PDF ingestion**: Add a PDF parser to `rag.py` (e.g., `pymupdf` or `unstructured`)
- **Webhook escalation**: Post escalated tickets to Slack / PagerDuty from `escalation.py`
