# E2B Code Interpreter + Kosha Cloud Persistent Analyst

Combines ephemeral Python execution in an E2B sandbox (`e2b-code-interpreter`) with persistent, strongly consistent search and memory in Kosha Cloud (`kosha-client`). Keeps Kosha credentials on the host orchestrator so untrusted sandboxed code never sees secrets.

## Setup

```bash
cp .env.example .env
pip install -r requirements.txt
python analyst.py
```

## Smoke test (exercises Kosha persistence layer; no E2B/OpenAI key required)

```bash
python smoke.py
```
