from langchain_mcp_adapters.client import MultiServerMCPClient
import logging
from langchain_ollama import ChatOllama
from langchain_core.messages import (
    HumanMessage,
    SystemMessage,
    AIMessage,
    ToolMessage,
)
from langgraph.graph import StateGraph, END, MessagesState, START
from langgraph.prebuilt import ToolNode, create_react_agent
from langchain_core.messages import ToolCall
import yaml
import asyncio
from agents import states
from utils import prompts
import json


with open("config/config.yaml") as f:
    config = yaml.safe_load(f)

llm = ChatOllama(model=config["model"])


async def mcp_tools_node(Input: str):
    client = MultiServerMCPClient(
        {
            config["name"]: {
                "transport": config["transport"],
                "command": config["command"],
                "args": [config["abs_path_to_MCP_server"]],
            }
        }
    )

    tools = await client.get_tools()
    print(f"Found {len(tools)} MCP tools: {[t.name for t in tools]}")

    llm_with_tools = llm.bind_tools(tools)
    tool_node = ToolNode(tools)

    async def react_node(state: states.MCPState):
        messages = [
            SystemMessage(content=prompts.REACT_PROMPT),
            HumanMessage(
                content=f"Task:\n{state.get('task', '')}\n\n ALL tool calls: \n {state.get('tool_call', '')}\n\n The output from last tool:\n"
            ),
        ]
        response = await llm.with_structured_output(states.ReAct).ainvoke(messages)

        return {
            "task": state.get("task", ""),
            "node_name": "react",
            "instruction": response.instruction,
            "output": response.output,
        }

    async def agent_node(state: states.MCPState):
        messages = [
            HumanMessage(
                content=f'{state.get("task","")}{state.get("instruction", "")}'
            )
        ]

        response = await llm_with_tools.ainvoke(messages)

        return {"messages": [response]}

    def should_continue(state: states.MCPState):
        if state["output"] != "":
            return END
        return "agent"

    graph = StateGraph(states.MCPState)
    graph.add_node("react", react_node)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", tool_node)

    graph.set_entry_point("react")

    graph.add_conditional_edges(
        "react",
        should_continue,
    )
    graph.add_edge("agent", "tools")
    graph.add_edge("tools", "react")

    MCP_agent = graph.compile()

    state = states._initialize_state(Input)

    result = await MCP_agent.ainvoke(state)
    return result


if __name__ == "__main__":
    ######
    Input = "I want to schedule an event for today at 6 PM that will last 2 hours, name it Potato."
    ######
    asyncio.run(mcp_tools_node(Input))
