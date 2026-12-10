import json
import os
import time
import urllib.request

from kosha_client import F, Kosha, KoshaClient


def opensearch_request(method: str, path: str, body: bytes, content_type: str = "application/json") -> dict:
    host = os.environ.get("KOSHA_HOST", "http://localhost:8080").rstrip("/")
    api_key = os.environ["KOSHA_API_KEY"]
    req = urllib.request.Request(
        f"{host}{path}",
        data=body,
        method=method,
        headers={
            "Authorization": f"ApiKey {api_key}",
            "Content-Type": content_type,
        },
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    index = f"cookbook-os-smoke-{int(time.time() * 1000)}"
    with Kosha() as kosha:
        ns = kosha.namespace(index)
        try:
            ndjson = "\n".join([
                json.dumps({"index": {"_index": index, "_id": "1"}}),
                json.dumps({"title": "Breach notification policy", "status": "published", "year": 2026}),
                json.dumps({"index": {"_index": index, "_id": "2"}}),
                json.dumps({"title": "Draft memo", "status": "draft", "year": 2023}),
            ]) + "\n"
            bulk_res = opensearch_request("POST", "/opensearch/_bulk", ndjson.encode("utf-8"), "application/x-ndjson")
            assert bulk_res.get("errors") is False, bulk_res

            os_res = opensearch_request(
                "POST",
                f"/opensearch/{index}/_search",
                json.dumps({"query": {"match": {"title": "breach"}}}).encode("utf-8"),
            )
            assert os_res["hits"]["hits"][0]["_id"] == "1", os_res

            shim = KoshaClient(
                hosts=[os.environ.get("KOSHA_HOST", "http://localhost:8080")],
                api_key=os.environ["KOSHA_API_KEY"],
            )
            shim_res = shim.search(index=index, body={"query": {"match": {"title": "breach"}}})
            assert shim_res["hits"]["hits"][0]["_id"] == "1", shim_res

            v1_res = ns.search("breach", filter=F.eq("status", "published"), limit=5)
            assert [h["id"] for h in v1_res["hits"]] == ["1"], v1_res
            print("opensearch-migration smoke ok: /opensearch/* + KoshaClient + /v1 verified")
        finally:
            ns.drop()


if __name__ == "__main__":
    main()
