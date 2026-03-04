import os

from langchain_anthropic import ChatAnthropic
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import MessagesState, StateGraph, START
from langgraph.prebuilt import ToolNode, tools_condition

memory = MemorySaver()


def _build_nexus_config() -> dict:
    nexus_url = os.environ["NEXUS_URL"]
    nexus_token = os.environ["NEXUS_TOKEN"]
    return {
        "civic-nexus": {
            "transport": "streamable_http",
            "url": nexus_url,
            "headers": {"Authorization": f"Bearer {nexus_token}"},
        }
    }


async def create_agent():
    """Connect to Civic Nexus and return compiled graph."""
    client = MultiServerMCPClient(_build_nexus_config())
    tools = await client.get_tools()
    model = ChatAnthropic(model="claude-sonnet-4-5").bind_tools(tools)

    def call_model(state: MessagesState):
        return {"messages": [model.invoke(state["messages"])]}

    graph = (
        StateGraph(MessagesState)
        .add_node("agent", call_model)
        .add_node("tools", ToolNode(tools))
        .add_edge(START, "agent")
        .add_conditional_edges("agent", tools_condition)
        .add_edge("tools", "agent")
        .compile(checkpointer=memory)
    )

    return graph
