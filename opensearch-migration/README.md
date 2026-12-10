# OpenSearch / Elasticsearch → Kosha Drop-In Migration Demo

Demonstrates all three migration paths side-by-side against one Kosha server:
1. **Server-side `/opensearch/*` HTTP routes** (`_bulk` and `_search` with HTTP Basic / Bearer auth).
2. **Python `KoshaClient` compatibility shim** (drop-in replacement for `opensearch-py` queries).
3. **Native `/v1` `Kosha` SDK** (upgrading to `NATURAL_LANGUAGE_SCHEMA`, filters, and hybrid search).

## Setup

```bash
cp .env.example .env
pip install -r requirements.txt
python migrate.py
```

## Smoke test

```bash
python smoke.py
```
