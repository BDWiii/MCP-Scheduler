#
#
#
# these couple ideas also works fine, consider them as alternatives for your taste :)
#
#
#
# HONOR #1
# ===================== pre-built react_agent use =====================
# ======================================================================
#
# async def mcp_tools_node():
#     client = MultiServerMCPClient(
#         {
#             config["name"]: {
#                 "transport": config["transport"],
#                 "command": config["command"],
#                 "args": [config["abs_path_to_MCP_server"]],
#             }
#         }
#     )

#     tools = await client.get_tools()
#     print(f"Found {len(tools)} MCP tools: {[tool.name for tool in tools]}")

#     llm_with_tools = llm.bind_tools(tools)
#     agent = create_react_agent(model=llm_with_tools, tools=tools)

#     response = await agent.ainvoke(
#         {
#             "messages": [
#                 SystemMessage(content=prompts.TOOLS_PROMPT),
#                 HumanMessage(content=f"delete any event from today, remember deleting events needs event_id, so you will use couple tools to do so"),
#             ]
#         }
#     )

#     if isinstance(response, AIMessage) and response.tool_calls:
#         for call in response.tool_calls:
#             tool_name = call["name"]
#             params = call["args"]
#             tool = next(t for t in tools if t.name == tool_name)
#             tool_result = await tool.invoke(params)
#             print(f"Tool '{tool_name}' result:", tool_result)
#         return tool_result
#     else:
#         return response
# if __name__ == "__main__":
#     asyncio.run(mcp_tools_node())


# Honor #2
# =========================== Simple 2 node graph ==========================
# ===========================================================================
#
# async def mcp_tools_node():
#     client = MultiServerMCPClient(
#         {
#             config["name"]: {
#                 "transport": config["transport"],
#                 "command": config["command"],
#                 "args": [config["abs_path_to_MCP_server"]],
#             }
#         }
#     )
#     tools = await client.get_tools()
#     print(f"Found {len(tools)} MCP tools: {[t.name for t in tools]}")

#     llm_with_tools = llm.bind_tools(tools)
#     tool_node = ToolNode(tools)

#     async def agent_node(state: states.MCPStateSimple):
#         messages = [
#             SystemMessage(content=prompts.MCP_PROMPT),
#             HumanMessage(
#                 content=f"{state.get("task","")}\n\n {state.get("messages","")}"
#             ),
#         ]

#         response = await llm_with_tools.ainvoke(messages)
#         return {"messages": [response]}

#     def should_continue(state: states.MCPStateSimple):
#         messages = state["messages"]
#         last_message = messages[-1]
#         if last_message.tool_calls:
#             return "tools"
#         return END

#     graph = StateGraph(states.MCPState)
#     graph.add_node("agent", agent_node)
#     graph.add_node("tools", tool_node)

#     graph.add_edge(START, "agent")

#     graph.add_conditional_edges(
#         "agent",
#         should_continue,
#     )
#     graph.add_edge("tools", "agent")

#     MCP_agent = graph.compile()

#     ### Sample usage

#     Input = "I want to schedule an event called potato meeting for today at 6 PM that will last 2 hours."
#     state = states._initialize_state_simple(Input)
#     result = await MCP_agent.ainvoke(state)
#     return result


# if __name__ == "__main__":
#     asyncio.run(mcp_tools_node())


#
# Honor #3
# ======================== Wrapped in a Class instead =======================================
# ======================================================================================


# class MCPAgent:
#     def __init__(self, llm):
#         self.llm = llm

#         build_mcp = StateGraph(states.MCPState)

#         build_mcp.add_node("agent", self.agent_node)
#         build_mcp.add_node("tool_use", self.mcp_tools_node)
#         build_mcp.add_node("finish", self.finish_node)

#         build_mcp.set_entry_point("agent")

#         build_mcp.add_conditional_edges(
#             "agent",
#             self.decision,
#             {"tool_use": "tool_use", "finish": "finish"},
#         )

#         build_mcp.add_edge("tool_use", "agent")

#         self.mcp_agent = build_mcp.compile()

#     def agent_node(self, state: states.MCPState):
#         messages = [
#             SystemMessage(content=prompts.REACT_PROMPT),
#             HumanMessage(
#                 content=f'{state.get("task", "")}\n\n node_name: {state.get("node_name", "")}\n\n History of reasoning and observations: {state.get("observation", "")}'
#             ),
#         ]

#         response = self.llm.with_structured_output(states.ReAct).invoke(messages)

#         return {
#             "node_name": "agent",
#             "next_node": response.next_node,
#             "thought": response.thought + response.reason,
#             # "MCP": response.content,
#         }

#     async def mcp_tools_node(self, state: states.MCPState):

#         client = MultiServerMCPClient(
#             {
#                 config["name"]: {
#                     "transport": config["transport"],
#                     "command": config["command"],
#                     "args": [config["abs_path_to_MCP_server"]],
#                 }
#             }
#         )
#         tools = await client.get_tools()
#         print(f"Found {len(tools)} MCP tools: {[tool.name for tool in tools]}")

#         self.llm_with_tools = self.llm.bind_tools(tools)
#         messages = [
#             SystemMessage(content=prompts.TOOLS_PROMPT),
#             HumanMessage(
#                 content=f'Task:{state.get("task", "")}\n\n the reasoning so far: {state.get("observation", "")}'
#             ),
#         ]

#         response = self.llm_with_tools.invoke(messages)

#         return {
#             "node_name": "MCP_tools",
#             "MCP": response,
#             "observation": response,
#             "tools": [tool.name for tool in tools],
#         }

#     def finish_node(self, state: states.MCPState):
#         """i've made this node solely to give the user feedback on what happened, good for both debugging and separation of concerns"""

#         messages = [
#             SystemMessage(content=prompts.FINISH_PROMPT),
#             HumanMessage(
#                 content=f'{state.get("task", "")}\n\n the last thought and observation:{state.get("thought","")} {state.get("observation", "")}\n\n {state.get("output", "")}'
#             ),
#         ]

#         response = self.llm.invoke(messages)

#         return {"node_name": "finish", "output": response.content}

#     def decision(self, state: states.MCPState):
#         if state["next_node"] == "tool_use":
#             return "tool_use"
#         else:
#             return "finish"


# # testing
# if __name__ == "__main__":
#     test = "I want to schedule an event called potato meeting for today at 6 PM that will last 2 hours."

#     llm = ChatOllama(model=config["model"])

#     agent = MCPAgent(llm)

#     initial_state = states._initialize_state(test)

#     print("=== STARTING MCP ===")
#     result = asyncio.run(agent.mcp_agent.ainvoke(initial_state))
