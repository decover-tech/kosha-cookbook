import asyncio
import datetime
import time

from kosha_client import AsyncKosha, F, NATURAL_LANGUAGE_SCHEMA


async def main() -> None:
    ns_name = f"cookbook-lg-smoke-{int(time.time() * 1000)}"
    branch_name = f"{ns_name}-eval"
    async with AsyncKosha() as kosha:
        mem = kosha.namespace(ns_name, types={"user_id": "keyword", "recorded_at": "date"})
        branch = None
        try:
            await mem.create(schema=NATURAL_LANGUAGE_SCHEMA)
            now = datetime.datetime.now(datetime.timezone.utc).isoformat()
            # Strong consistency: searchable immediately without flush()
            await mem.upsert([
                {"id": "m1", "user_id": "u1", "body": "User prefers concise bullets and US Pacific time.", "recorded_at": now},
                {"id": "m2", "user_id": "u2", "body": "User prefers verbose prose and London time.", "recorded_at": now},
            ])
            hits = (await mem.search("what timezone does the user prefer?", filter=F.eq("user_id", "u1"), limit=3))["hits"]
            assert len(hits) == 1 and hits[0]["id"] == "m1", hits

            # Verify copy-on-write branch isolation for graph evaluation runs
            branch = await mem.create_branch(branch_name)
            await branch.upsert([{"id": "m3", "user_id": "u1", "body": "Experimental preference only on branch.", "recorded_at": now}])
            assert (await mem.get("m3")) is None
            assert (await branch.get("m3")) is not None
            print("langgraph-memory-bot smoke ok:", hits[0]["document"]["body"])
        finally:
            if branch is not None:
                await branch.delete_branch()
            await mem.drop()


if __name__ == "__main__":
    asyncio.run(main())
