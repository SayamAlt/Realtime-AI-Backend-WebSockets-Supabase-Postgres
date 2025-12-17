# Realtime AI Backend  
**WebSockets · LLM Streaming · Supabase**

## Overview
This project implements a real-time conversational AI backend using **FastAPI**, **WebSockets**, **OpenAI LLM streaming**, and **Supabase (Postgres)**.  
It supports low-latency token streaming, multi-turn state management, conditional tool calling, persistent storage, and automated post-session summarization.

---

## Tech Stack
- **Backend:** FastAPI (async)
- **Realtime:** WebSockets
- **LLM:** OpenAI (streaming + tool calling)
- **Database:** Supabase (Postgres)
- **Frontend:** Minimal HTML + JavaScript

---

## Core Features
- **Realtime Streaming:** Token-by-token AI responses over WebSockets  
- **Complex LLM Logic:** Conditional tool/function calling and multi-turn state  
- **Persistence:** Session metadata + detailed event logs in Supabase  
- **Post-Session Automation:** LLM-generated session summary on disconnect  

---

## Database Schema

```sql
create table sessions (
    session_id text primary key,
    user_id text,
    start_time timestamptz default now(),
    end_time timestamptz,
    duration_seconds integer,
    summary text
);

create table session_events (
    id bigserial primary key,
    session_id text references sessions(session_id),
    event_type text,
    content text,
    created_at timestamptz default now()
);
```

## Project Structure

```code
app/
├── main.py           # FastAPI application entry point
├── websocket.py      # WebSocket session handler
├── llm.py            # LLM streaming and tool integration
├── tools.py          # Internal tool/function logic
├── post_session.py   # Post-session summarization logic
├── db.py             # Supabase database operations

frontend/
└── index.html        # Minimal WebSocket-based UI
```

## Setup

```bash
git clone <repo-url>
cd <repo>
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create .env:

```env
OPENAI_API_KEY=your_openai_key
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
```

## Run Server

```bash
uvicorn app.main:app --reload
```

WebSocket Endpoint:

```code
ws://localhost:8000/ws/session/{session_id}
```

## Notes

- Tool calls are only triggered for memory/recall-related queries
- Session summary is generated automatically when the client disconnects
- UI is intentionally minimal; focus is on backend architecture


