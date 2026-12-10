# FastAPI Agentic Search & Ranged Read Backend

An async FastAPI service backed by `kosha_client.AsyncAgentTools`, exposing `/search`, `/read` (line/page ranges), and `/ask` (OpenAI tool-calling loop with compact 500-char snippets + ranged reads).

## Setup

```bash
cp .env.example .env
pip install -r requirements.txt
uvicorn app:app --reload
```

## Smoke test (no LLM key required)

```bash
python smoke.py
```
