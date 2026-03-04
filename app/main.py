from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app.agent import create_agent

load_dotenv()

graph = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global graph
    graph = await create_agent()
    print("Agent ready — MCP connected to Civic Nexus")
    yield


app = FastAPI(lifespan=lifespan)

static_dir = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")


class ChatRequest(BaseModel):
    message: str
    thread_id: str


@app.get("/")
async def index():
    return FileResponse(static_dir / "index.html")


@app.post("/api/chat")
async def chat(req: ChatRequest):
    config = {"configurable": {"thread_id": req.thread_id}}
    result = await graph.ainvoke(
        {"messages": [{"role": "user", "content": req.message}]},
        config=config,
    )
    ai_message = result["messages"][-1]

    tool_calls = []
    for msg in result["messages"]:
        if hasattr(msg, "tool_calls") and msg.tool_calls:
            for tc in msg.tool_calls:
                tool_calls.append({"name": tc["name"], "args": tc["args"]})

    return {
        "response": ai_message.content,
        "tool_calls": tool_calls,
    }
