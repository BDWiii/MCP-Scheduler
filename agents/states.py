from typing import Any, List, Dict, Literal, Annotated, Optional, TypedDict
from pydantic import BaseModel, Field
import operator
from langchain_core.messages import BaseMessage, HumanMessage, AnyMessage
from langgraph.graph.message import add_messages

# ======================= Validation =======================


class ReAct(BaseModel):
    instruction: str
    output: str


class Query(BaseModel):
    query: List[str]
    max_results: int = 3


class URL(BaseModel):
    url: str


# ======================= States =======================


class MCPState(TypedDict):
    task: str
    tool_call: List[BaseMessage]
    all_tool_calls: List[Any]
    instruction: str
    output: str
    node_name: str
    next_node: str
    messages: Annotated[list[AnyMessage], add_messages]
    # tools: List[str]


class GoogleCalenderState(TypedDict):
    task: str
    messages: List[BaseMessage]
    node_name: str
    output: str


# ==================== Initialization ====================
Input = "we will see about that"


def _initialize_state(Input) -> MCPState:
    return {
        "task": Input,
        "tool_call": [],
        "all_tool_calls": [],
        "output": "",
        "messages": [],
        "node_name": "",
        "next_node": "",
    }


# that cute little annotated + add_messages combo makes bloated history.
# class MessagesState(TypedDict):
#     messages: Annotated[list[AnyMessage], add_messages]
