# LangGraph Stateful Memory Bot with AsyncKosha

Reuses one `AsyncKosha` client across LangGraph steps with `NATURAL_LANGUAGE_SCHEMA`, immediate read-your-writes recall (`consistency="strong"`), and copy-on-write branch sandboxes for isolated evaluations.

## Setup

```bash
cp .env.example .env
pip install -r requirements.txt
python agent.py
```

## Smoke test (no LLM key required)

```bash
python smoke.py
```
