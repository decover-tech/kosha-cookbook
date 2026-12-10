import time

from kosha_client import Kosha, NATURAL_LANGUAGE_SCHEMA


def main() -> None:
    ns_name = f"cookbook-e2b-smoke-{int(time.time() * 1000)}"
    with Kosha() as kosha:
        kb = kosha.namespace(ns_name)
        try:
            kb.create(schema=NATURAL_LANGUAGE_SCHEMA)
            kb.upsert([
                {
                    "id": "list-rates",
                    "title": "Kosha Cloud Launch list rates",
                    "body": "Storage: $0.165/GB-month. Writes: $1.00/GB. Queries: $0.50 per GB per 1M queries.",
                }
            ])
            hits = kb.search("storage and query rates", limit=3)["hits"]
            assert hits and hits[0]["id"] == "list-rates", hits

            # Simulate persisting a calculation back to Kosha across runs
            monthly = round(20 * 0.165 + 5 * 1.0 + 2 * (20 * 0.50), 2)
            kb.upsert([{"id": "finding-1", "title": "20 GB Cost Breakdown", "body": f"Total monthly cost: ${monthly}"}])
            recalled = kb.search("20 GB cost breakdown", limit=2)["hits"]
            assert any(h["id"] == "finding-1" for h in recalled), recalled
            print(f"e2b-kosha-analyst smoke ok: monthly=${monthly}")
        finally:
            kb.drop()


if __name__ == "__main__":
    main()
