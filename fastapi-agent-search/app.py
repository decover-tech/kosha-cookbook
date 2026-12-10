import json
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from openai import AsyncOpenAI
from pydantic import BaseModel

from kosha_client import AsyncAgentTools, KoshaRequestError

NAMESPACE = os.environ.get("KOSHA_NAMESPACE", "cookbook-fastapi")
tools_client: AsyncAgentTools | None = None
openai_client: AsyncOpenAI | None = None


@asynccontextmanager
async def lifespan(_app: FastAPI):
    global tools_client, openai_client
    tools_client = AsyncAgentTools(namespace=NAMESPACE)
    openai_client = AsyncOpenAI()
    try:
        yield
    finally:
        await tools_client.aclose()


app = FastAPI(title="Kosha Agentic Search API", lifespan=lifespan)


class AskRequest(BaseModel):
    question: str


@app.get("/search")
async def search(q: str, limit: int = 5):
    assert tools_client is not None
    try:
        return await tools_client.search(q, max_results=limit)
    except KoshaRequestError as exc:
        raise HTTPException(status_code=exc.status_code, detail={"code": exc.code, "error": exc.error})


@app.get("/read")
async def read_slice(path: str, start_line: int = 1, end_line: int = 40):
    assert tools_client is not None
    try:
        return await tools_client.read(path=path, start_line=start_line, end_line=end_line)
    except KoshaRequestError as exc:
        raise HTTPException(status_code=exc.status_code, detail={"code": exc.code, "error": exc.error})


@app.post("/ask")
async def ask(req: AskRequest):
    assert tools_client is not None and openai_client is not None
    tool_defs = [
        {
            "type": "function",
            "function": {
                "name": "search_docs",
                "description": "Search indexed documents in Kosha. Returns compact snippets and paths.",
                "parameters": {
                    "type": "object",
                    "properties": {"query": {"type": "string"}, "limit": {"type": "integer"}},
                    "required": ["query"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "read_doc",
                "description": "Read a 1-based inclusive line range from a document path.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string"},
                        "start_line": {"type": "integer"},
                        "end_line": {"type": "integer"},
                    },
                    "required": ["path"],
                },
            },
        },
    ]
    messages: list = [
        {"role": "system", "content": "Search with search_docs, verify exact lines with read_doc, and cite paths."},
        {"role": "user", "content": req.question},
    ]

    for _ in range(4):
        resp = await openai_client.chat.completions.create(
            model="gpt-4o", temperature=0, messages=messages, tools=tool_defs
        )
        msg = resp.choices[0].message
        messages.append(msg)
        if not msg.tool_calls:
            return {"answer": msg.content}
        for call in msg.tool_calls:
            args = json.loads(call.function.arguments)
            try:
                if call.function.name == "search_docs":
                    out = await tools_client.search(args["query"], max_results=args.get("limit", 5))
                elif call.function.name == "read_doc":
                    out = await tools_client.read(
                        path=args["path"],
                        start_line=args.get("start_line", 1),
                        end_line=args.get("end_line", 40),
                    )
                else:
                    out = {"error": "unknown_tool"}
            except KoshaRequestError as exc:
                out = {"error": exc.code, "message": exc.error}
            messages.append({"role": "tool", "tool_call_id": call.id, "content": json.dumps(out)})

    return {"answer": "Reached max tool turns without final answer."}
