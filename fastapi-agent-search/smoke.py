import asyncio
import time

from kosha_client import AsyncAgentTools, AsyncKosha, NATURAL_LANGUAGE_SCHEMA


async def main() -> None:
    ns_name = f"cookbook-fastapi-smoke-{int(time.time() * 1000)}"
    async with AsyncKosha() as kosha, AsyncAgentTools(namespace=ns_name) as tools:
        ns = kosha.namespace(ns_name, types={"path": "keyword"})
        try:
            await ns.create(schema=NATURAL_LANGUAGE_SCHEMA)
            await ns.upsert([
                {
                    "id": "policy-1",
                    "path": "/policies/rollback.md",
                    "body": "Line 1: Deploy Policy\nLine 2: Hold canary at 10% for 15 minutes.\nLine 3: Automatic rollback if 5xx error rate exceeds 0.5%.",
                }
            ])

            listed = await tools.ls("/policies")
            assert any(f.get("path") == "/policies/rollback.md" for f in listed.get("entries", [])), listed

            res = await tools.search("automatic rollback threshold", max_results=3)
            assert res["hits"][0]["path"] == "/policies/rollback.md", res

            excerpt = await tools.read(path="/policies/rollback.md", start_line=2, end_line=3)
            assert "0.5%" in excerpt["text"], excerpt
            print("fastapi-agent-search smoke ok:", excerpt["text"].replace("\n", " | "))
        finally:
            await ns.drop()


if __name__ == "__main__":
    asyncio.run(main())
