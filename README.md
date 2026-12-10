# Kosha Cookbook

Runnable, end-to-end starter apps for [**Kosha**](https://getkosha.dev/) — the Apache-2.0, S3/GCS-backed Rust search engine with BM25, dense & sparse kNN, hybrid RRF, nested aggregations, ranged `/read`, copy-on-write branches, `/opensearch/*` compatibility, and Hosted MCP.

Every starter targets **Kosha Cloud** (`https://api.getkosha.dev` — free zero-card Sandbox tier with bundled `all-minilm-l6-v2@1` embeddings) or a **local standalone Docker container** (`decoverai/kosha:latest`), and is smoke-tested nightly in CI against live Kosha.

## Starters

| Starter | Stack | What it demonstrates |
| --- | --- | --- |
| [`nextjs-vercel-ai-rag`](./nextjs-vercel-ai-rag) | TypeScript · Next.js · Vercel AI SDK · `@decover/kosha` | Streaming hybrid RAG over PDFs/docs with inline `[source p.N]` citations and ranged `/read`. |
| [`fastapi-agent-search`](./fastapi-agent-search) | Python · FastAPI · OpenAI / Anthropic · `kosha-client` | Agentic `search_docs` + ranged `read_doc` backend backed by `AsyncAgentTools`. |
| [`langgraph-memory-bot`](./langgraph-memory-bot) | Python · LangGraph · `AsyncKosha` | Multi-turn stateful memory reusing one `AsyncKosha` client across graph steps with `NATURAL_LANGUAGE_SCHEMA`, recency decay, and CoW branch sandboxes. |
| [`e2b-kosha-analyst`](./e2b-kosha-analyst) | Python · E2B Code Interpreter · OpenAI · `kosha-client` | Two-tool agent pairing ephemeral E2B Python execution with persistent Kosha Cloud search and expiring namespace-scoped API keys. |
| [`log-analytics-grafana`](./log-analytics-grafana) | Docker Compose · Grafana · Python | `decoverai/kosha:latest` + pre-provisioned Grafana OpenSearch datasource/dashboard, `dynamic_mapping: "log"`, TWCS `time_partition`, retention, and nested aggregations. |
| [`opensearch-migration`](./opensearch-migration) | Python · OpenSearch HTTP · `KoshaClient` · `kosha-client` | Side-by-side migration from `/opensearch/_bulk` & `_search` to `KoshaClient` shim and native `/v1` hybrid search. |

## Quick start

### Option A: Kosha Cloud (free zero-card Sandbox)
1. [Sign up for Kosha Cloud](https://getkosha.dev/signup/?signup_source=cookbook_readme&next=%2Fdashboard%2F%3Ftab%3Dconnect) and copy an API key from **Dashboard → Connect**.
2. Copy any starter's `.env.example` to `.env` and set `KOSHA_HOST=https://api.getkosha.dev` and `KOSHA_API_KEY`.

### Option B: Local Docker (standalone)
```bash
docker run --rm -p 8080:8080 \
  -e KOSHA_API_KEY=sk-kosha-dev \
  -e KOSHA_ROLE=standalone \
  decoverai/kosha:latest
```
Then set `KOSHA_HOST=http://localhost:8080` and `KOSHA_API_KEY=sk-kosha-dev`.

## Links
- Documentation: https://docs.getkosha.dev/
- Cookbook gallery: https://docs.getkosha.dev/cookbook/
- Public Docs MCP (zero-auth): `https://docs.getkosha.dev/mcp`
- Engine source: https://github.com/decover-tech/kosha
