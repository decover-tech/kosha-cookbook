import json
import os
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
    index = os.environ.get("KOSHA_NAMESPACE", "cookbook-os-demo")

    # 1. Server-side /opensearch/_bulk NDJSON ingest
    ndjson = "\n".join([
        json.dumps({"index": {"_index": index, "_id": "1"}}),
        json.dumps({"title": "Breach notification policy", "status": "published", "year": 2026}),
        json.dumps({"index": {"_index": index, "_id": "2"}}),
        json.dumps({"title": "Legacy archive draft", "status": "draft", "year": 2023}),
    ]) + "\n"
    bulk_res = opensearch_request("POST", "/opensearch/_bulk", ndjson.encode("utf-8"), "application/x-ndjson")
    print("1. /opensearch/_bulk errors:", bulk_res.get("errors"))

    # 2. Server-side /opensearch/{index}/_search
    search_body = json.dumps({
        "query": {
            "bool": {
                "must": [{"match": {"title": "breach"}}],
                "filter": [{"term": {"status": "published"}}],
            }
        }
    }).encode("utf-8")
    os_res = opensearch_request("POST", f"/opensearch/{index}/_search", search_body)
    print("2. /opensearch/_search total:", os_res["hits"]["total"])

    # 3. Python KoshaClient OpenSearch shim
    shim = KoshaClient(
        hosts=[os.environ.get("KOSHA_HOST", "http://localhost:8080")],
        api_key=os.environ["KOSHA_API_KEY"],
    )
    shim_res = shim.search(index=index, body={"query": {"match": {"title": "breach"}}})
    print("3. KoshaClient shim hits:", len(shim_res["hits"]["hits"]))

    # 4. Native /v1 Kosha SDK
    with Kosha() as kosha:
        ns = kosha.namespace(index)
        v1_res = ns.search("breach", filter=F.eq("status", "published"), limit=5)
        print("4. Native /v1 hits:", [h["id"] for h in v1_res["hits"]])


if __name__ == "__main__":
    main()
