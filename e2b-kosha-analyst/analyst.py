import json
import uuid

from e2b_code_interpreter import Sandbox
from openai import OpenAI

from kosha_client import Kosha, KoshaRequestError, NATURAL_LANGUAGE_SCHEMA


def main() -> None:
    client = OpenAI()
    tools = [
        {
            "type": "function",
            "function": {
                "name": "search_knowledge",
                "description": "Search persistent notes and metrics stored in Kosha Cloud.",
                "parameters": {
                    "type": "object",
                    "properties": {"query": {"type": "string"}},
                    "required": ["query"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "run_python",
                "description": "Execute Python code inside an isolated E2B sandbox.",
                "parameters": {
                    "type": "object",
                    "properties": {"code": {"type": "string"}},
                    "required": ["code"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "save_finding",
                "description": "Persist a verified analysis summary to Kosha for future runs.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string"},
                        "body": {"type": "string"},
                    },
                    "required": ["title", "body"],
                },
            },
        },
    ]

    with Kosha() as kosha, Sandbox.create() as sandbox:
        kb = kosha.namespace("cookbook-e2b-analyst")
        kb.create(schema=NATURAL_LANGUAGE_SCHEMA)
        kb.upsert([
            {
                "id": "list-rates",
                "title": "Kosha Cloud Launch list rates",
                "body": "Storage: $0.165/GB-month. Writes: $1.00/GB. Queries: $0.50 per GB per 1M queries (1.28 GB floor).",
            }
        ])

        def dispatch(name: str, args: dict) -> str:
            try:
                if name == "search_knowledge":
                    hits = kb.search(args["query"], limit=5)["hits"]
                    return json.dumps([h["document"] for h in hits])
                if name == "run_python":
                    ex = sandbox.run_code(args["code"])
                    out = ex.text or "".join(ex.logs.stdout)
                    return json.dumps({"output": out, "error": str(ex.error) if ex.error else None})
                if name == "save_finding":
                    doc_id = f"finding-{uuid.uuid4().hex[:8]}"
                    kb.upsert([{"id": doc_id, "title": args["title"], "body": args["body"]}])
                    return json.dumps({"saved": doc_id})
                return json.dumps({"error": "unknown_tool"})
            except KoshaRequestError as exc:
                return json.dumps({"error": exc.code, "message": exc.error})

        messages: list = [
            {
                "role": "system",
                "content": "Look up figures via search_knowledge, calculate in run_python, then save the verified summary with save_finding.",
            },
            {
                "role": "user",
                "content": "Compute monthly Kosha Cloud cost for 20 GB stored, 5 GB written, and 2M queries over the 20 GB index, and save it.",
            },
        ]

        for _ in range(6):
            resp = client.chat.completions.create(model="gpt-4o", temperature=0, messages=messages, tools=tools)
            msg = resp.choices[0].message
            messages.append(msg)
            if not msg.tool_calls:
                print(msg.content)
                break
            for call in msg.tool_calls:
                messages.append({
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": dispatch(call.function.name, json.loads(call.function.arguments)),
                })


if __name__ == "__main__":
    main()
