# Log Analytics + Grafana Starter (Docker Compose)

Runs `decoverai/kosha:latest` alongside a pre-provisioned Grafana instance talking directly to Kosha's `/opensearch/*` endpoint, with `dynamic_mapping: "log"`, time-partitioned segments, and nested `date_histogram` + `terms` aggregations.

## Setup

```bash
docker compose up -d
pip install kosha-client
export KOSHA_HOST=http://localhost:8080
export KOSHA_API_KEY=sk-kosha-dev
python seed_logs.py
```

Open Grafana at `http://localhost:3001` (`admin` / `admin`) and explore the **Kosha Logs** OpenSearch datasource.

## Smoke test

```bash
python smoke.py
```
