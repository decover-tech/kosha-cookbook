# Next.js + Vercel AI SDK Hybrid RAG over PDFs & Docs

A streaming Next.js App Router chat backend using `@decover/kosha`, Vercel AI SDK `streamText`, hybrid BM25 + vector RRF search, and exact line/page citations via `POST /v1/namespaces/{ns}/read`.

## Setup

```bash
cp .env.example .env.local
npm install
npx tsx scripts/seed.ts
npm run dev
```

## Smoke test (runs against Kosha Cloud or local Docker, no OpenAI key needed)

```bash
export KOSHA_HOST=http://localhost:8080
export KOSHA_API_KEY=sk-kosha-dev
node smoke.mjs
```
