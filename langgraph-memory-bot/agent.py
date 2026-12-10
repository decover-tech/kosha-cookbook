import asyncio
import datetime
import json
import uuid
from typing import Annotated, TypedDict

from langchain_core.messages import BaseMessage, HumanMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

from kosha_client import AsyncKosha, F, KoshaRequestError, NATURAL_LANGUAGE_SCHEMA


class State(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


async def main() -> None:
    async with AsyncKosha() as kosha:
        mem = kosha.namespace("cookbook-langgraph-memory", types={"user_id": "keyword", "recorded_at": "date"})
        await mem.create(schema=NATURAL_LANGUAGE_SCHEMA)

        @tool
        async def remember(user_id: str, fact: str) -> str:
            """Store a preference or decision in Kosha (searchable immediately on the next step)."""
            doc_id = f"mem-{uuid.uuid4().hex[:8]}"
            now = datetime.datetime.now(datetime.timezone.utc).isoformat()
            await mem.upsert([{"id": doc_id, "user_id": user_id, "body": fact, "recorded_at": now}])
            return json.dumps({"stored": doc_id})

        @tool
        async def recall(user_id: str, query: str) -> str:
            """Recall stored memories for user_id matching a natural-language question."""
            try:
                hits = (await mem.search(query, filter=F.eq("user_id", user_id), limit=5))["hits"]
                return json.dumps([{"id": h["id"], "body": h["document"].get("body", "")[:500]} for h in hits])
            except KoshaRequestError as exc:
                return json.dumps({"error": exc.code, "message": exc.error})

        tools = [remember, recall]
        llm = ChatOpenAI(model="gpt-4o", temperature=0).bind_tools(tools)

        async def model_node(state: State) -> dict:
            return {"messages": [await llm.ainvoke(state["messages"])]}

        def route(state: State) -> str:
            return "tools" if getattr(state["messages"][-1], "tool_calls", None) else END

        graph = StateGraph(State)
        graph.add_node("model", model_node)
        graph.add_node("tools", ToolNode(tools))
        graph.add_edge(START, "model")
        graph.add_conditional_edges("model", route, {"tools": "tools", END: END})
        graph.add_edge("tools", "model")
        app = graph.compile()

        out = await app.ainvoke({
            "messages": [HumanMessage(content="Remember for user u1: I prefer concise bullets and Pacific time. Then immediately recall u1's timezone.")]
        })
        print(out["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())
