# LangGraph + Civic Nexus Reference Implementation

A minimal reference implementation of a [LangGraph](https://github.com/langchain-ai/langgraph) agent connected to [Civic Nexus](https://nexus.civic.com) via MCP (Model Context Protocol). The agent uses Anthropic Claude for reasoning and accesses tools through your Nexus toolkit.

## Architecture

```
Browser (Chat UI) ←→ FastAPI ←→ LangGraph Agent ←→ Claude (LLM)
                                      │
                               MCP Client (langchain-mcp-adapters)
                                      │
                               Civic Nexus MCP Hub
```

- **LangGraph** orchestrates the agent loop (reason → tool call → reason)
- **langchain-mcp-adapters** connects to Civic Nexus over Streamable HTTP transport
- **MemorySaver** persists conversation history per thread (in-memory)
- **FastAPI** serves a simple chat UI and the `/api/chat` endpoint

## Prerequisites

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) package manager
- An [Anthropic API key](https://console.anthropic.com)
- A [Civic Nexus](https://nexus.civic.com) account with a configured toolkit

## Quick Start

### 1. Clone and install

```bash
git clone https://github.com/titus-civic/langchain-nexus-reference-implementation.git
cd langchain-nexus-reference-implementation
uv sync
```

### 2. Configure environment

```bash
cp .env.example .env
```

Edit `.env` with your values:

| Variable | Description |
|---|---|
| `ANTHROPIC_API_KEY` | Your Anthropic API key |
| `NEXUS_URL` | Your full Nexus toolkit URL (e.g. `https://nexus.civic.com/hub/mcp?accountId=...&profile=...`) |
| `NEXUS_TOKEN` | A Civic token generated from [nexus.civic.com](https://nexus.civic.com) |

### 3. Run

```bash
uv run uvicorn app.main:app --reload
```

Open [http://localhost:8000](http://localhost:8000) and start chatting. The agent will automatically discover and use the tools available in your Nexus toolkit.

## Project Structure

```
├── app/
│   ├── agent.py          # LangGraph StateGraph with Claude + MCP tools
│   ├── main.py           # FastAPI server (serves UI + /api/chat)
│   └── static/
│       └── index.html    # Chat interface
├── .env.example          # Environment variable template
└── pyproject.toml        # Dependencies
```

## How It Works

1. On startup, the FastAPI server connects to Civic Nexus via `MultiServerMCPClient` and discovers available tools
2. A LangGraph `StateGraph` is compiled with two nodes: `agent` (Claude) and `tools` (MCP tool executor)
3. When you send a message, the graph runs the agent loop — Claude decides whether to call tools or respond directly
4. Tool calls are routed through MCP to Civic Nexus, which executes them against your connected services
5. Conversation memory persists across messages within the same browser session (each tab gets a unique thread ID)

## Civic Nexus Configuration

- **Toolkits** are configured at [nexus.civic.com](https://nexus.civic.com) — group the tools your agent needs into a dedicated toolkit
- **Profiles are locked by default** — the agent can only use tools in its assigned toolkit
- **Civic tokens** are time-limited — regenerate them from the Nexus dashboard when they expire
- See the [Civic Nexus agent docs](https://docs.civic.com/nexus/quickstart/clients/agents) for more details

## Key Dependencies

| Package | Purpose |
|---|---|
| [langgraph](https://github.com/langchain-ai/langgraph) | Agent orchestration with memory |
| [langchain-anthropic](https://github.com/langchain-ai/langchain-anthropic) | Claude LLM integration |
| [langchain-mcp-adapters](https://github.com/langchain-ai/langchain-mcp-adapters) | MCP tool adapter for LangGraph |
| [fastapi](https://fastapi.tiangolo.com) | Web server |
