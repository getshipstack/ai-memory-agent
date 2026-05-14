# Personal AI Memory Agent

A personal AI assistant that remembers you across conversations using RAG and vector embeddings. Built with FastAPI, React, Claude API, Ollama, and Supabase pgvector.

![Python](https://img.shields.io/badge/Python-3.10+-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green) ![React](https://img.shields.io/badge/React-18+-61DAFB) ![License](https://img.shields.io/badge/License-MIT-yellow)

---

## What It Does

Most AI chats start fresh every time. This one doesn't.

Every conversation triggers a three-step memory loop:

1. **Retrieve** — your message is converted to a vector and searched against stored memories. The most relevant ones are injected into Claude's context.
2. **Respond** — Claude replies with full awareness of what it knows about you.
3. **Store** — a memory extraction agent reviews the exchange and decides if anything is worth remembering long-term. If yes, it's embedded and saved to Supabase.

---

## Tech Stack

**Backend**
- FastAPI — async Python web framework
- Anthropic Claude API — chat agent + memory extraction agent
- Ollama + nomic-embed-text — local vector embeddings (free, private, runs on your machine)
- Supabase + pgvector — vector database for memory storage and similarity search

**Frontend**
- React + Vite — fast, minimal chat UI

---

## Project Structure

ai-memory-agent/
├── backend/
│   ├── main.py              # FastAPI app, routes
│   ├── memory.py            # Vector search and storage logic
│   ├── models.py            # Pydantic request/response models
│   ├── requirements.txt     # Python dependencies
│   └── agents/
│       ├── chat_agent.py    # Main conversational agent
│       └── memory_agent.py  # Memory extraction agent
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # Main chat UI
│   │   └── App.css          # Styles
│   ├── package.json
│   └── vite.config.js
├── .env.example             # Required environment variables
├── .gitignore
└── README.md

---

## Prerequisites

Before you start, you need:

- **Python 3.10+** — [download](https://python.org)
- **Node.js 18+** — [download](https://nodejs.org)
- **Ollama** — [download](https://ollama.ai) (runs embeddings locally for free)
- **Anthropic API key** — [get one](https://console.anthropic.com)
- **Supabase account** — [sign up free](https://supabase.com)

---

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/getshipstack/ai-memory-agent.git
cd ai-memory-agent
```

### 2. Set up environment variables

```bash
cp .env.example .env
```

Open `.env` and fill in your keys (see `.env.example` for what's needed).

### 3. Set up Supabase

In your Supabase project, run this SQL to create the memories table:

```sql
create extension if not exists vector;

create table memories (
  id uuid default gen_random_uuid() primary key,
  content text not null,
  embedding vector(768),
  created_at timestamp with time zone default now()
);

create or replace function match_memories(
  query_embedding vector(768),
  match_threshold float,
  match_count int
)
returns table (
  id uuid,
  content text,
  similarity float
)
language sql stable
as $$
  select
    id,
    content,
    1 - (embedding <=> query_embedding) as similarity
  from memories
  where 1 - (embedding <=> query_embedding) > match_threshold
  order by similarity desc
  limit match_count;
$$;
```

### 4. Pull the embedding model

```bash
ollama pull nomic-embed-text
```

### 5. Install backend dependencies

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 6. Install frontend dependencies

```bash
cd ../frontend
npm install
```

---

## Running the App

**Terminal 1 — Backend:**
```bash
cd backend
source .venv/bin/activate
uvicorn main:app --reload --port 8001
```

**Terminal 2 — Frontend:**
```bash
cd frontend
npm run dev
```

Open [http://localhost:5173](http://localhost:5173) in your browser.

---

## Environment Variables

| Variable | Where to get it |
|---|---|
| `ANTHROPIC_API_KEY` | [console.anthropic.com](https://console.anthropic.com) |
| `SUPABASE_URL` | Supabase project → Settings → API |
| `SUPABASE_KEY` | Supabase project → Settings → API → anon public |
| `OLLAMA_URL` | Default: `http://localhost:11434` (no signup needed) |

---

## How the Memory System Works

This project uses **RAG (Retrieval Augmented Generation)** — relevant information is retrieved from a database and injected into the AI's context before it responds.

1. You send a message
2. The backend converts your message into a 768-dimension vector using Ollama
3. That vector is compared against all stored memories using cosine similarity
4. The top matches are pulled from Supabase and added to Claude's system prompt
5. Claude responds with that context already loaded
6. A second Claude agent reads the exchange and decides what's worth saving
7. If something is worth saving, it gets embedded and stored for next time

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/chat` | Send a message, get a response + memories used |
| GET | `/memories` | View all stored memories |

---

## Built by ShipStack

Production-ready AI starter templates for self-taught builders.

- GitHub: [github.com/getshipstack](https://github.com/getshipstack)
