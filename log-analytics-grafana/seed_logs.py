import datetime
import os

from kosha_client import F, Kosha


def main() -> None:
    ns_name = os.environ.get("KOSHA_NAMESPACE", "http-logs")
    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
    rows = [
        {"id": "log-1", "@timestamp": (now - datetime.timedelta(minutes=30)).isoformat(), "service": "api", "status": 200, "latency_ms": 14, "message": "GET /v1/search ok"},
        {"id": "log-2", "@timestamp": (now - datetime.timedelta(minutes=20)).isoformat(), "service": "api", "status": 502, "latency_ms": 420, "message": "upstream timeout on /v1/search"},
        {"id": "log-3", "@timestamp": (now - datetime.timedelta(minutes=10)).isoformat(), "service": "ingest", "status": 200, "latency_ms": 38, "message": "flushed segment 12"},
        {"id": "log-4", "@timestamp": now.isoformat(), "service": "api", "status": 500, "latency_ms": 215, "message": "internal error on /v1/documents"},
    ]

    with Kosha() as kosha:
        logs = kosha.namespace(
            ns_name,
            types={"@timestamp": "date", "service": "keyword", "status": "integer", "latency_ms": "integer"},
        )
        logs.create(schema={"dynamic_mapping": "log", "time_field": "@timestamp"})
        logs.upsert(rows)

        summary = logs.aggregate(
            {
                "by_service": F.terms("service", size=10, avg_latency=F.metric("avg", "latency_ms")),
                "over_time": F.date_histogram("@timestamp", fixed_interval="15m"),
            },
            filter=F.range_("status", gte=500),
        )
        print("5xx summary:", summary["aggregations"])


if __name__ == "__main__":
    main()
