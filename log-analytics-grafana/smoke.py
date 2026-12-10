import datetime
import time

from kosha_client import F, Kosha


def main() -> None:
    ns_name = f"cookbook-logs-smoke-{int(time.time() * 1000)}"
    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
    rows = [
        {"id": "l1", "@timestamp": (now - datetime.timedelta(minutes=15)).isoformat(), "service": "api", "status": 200, "latency_ms": 12, "message": "ok"},
        {"id": "l2", "@timestamp": (now - datetime.timedelta(minutes=5)).isoformat(), "service": "api", "status": 502, "latency_ms": 400, "message": "upstream error"},
        {"id": "l3", "@timestamp": now.isoformat(), "service": "worker", "status": 500, "latency_ms": 180, "message": "crash"},
    ]
    with Kosha() as kosha:
        logs = kosha.namespace(
            ns_name,
            types={"@timestamp": "date", "service": "keyword", "status": "integer", "latency_ms": "integer"},
        )
        try:
            logs.create(schema={"dynamic_mapping": "log", "time_field": "@timestamp"})
            logs.upsert(rows)
            res = logs.aggregate(
                {"by_service": F.terms("service", size=10, avg_ms=F.metric("avg", "latency_ms"))},
                filter=F.range_("status", gte=500),
            )
            buckets = res["aggregations"]["by_service"]["buckets"]
            assert len(buckets) == 2, buckets
            print("log-analytics-grafana smoke ok:", buckets)
        finally:
            logs.drop()


if __name__ == "__main__":
    main()
