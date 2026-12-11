# tools/langchain_agent.py

from langgraph.graph import StateGraph, END
from langchain_core.messages import AIMessage
from typing import TypedDict, List, Any
from tools.langchain_tools import (
    process_refund,
    process_replacement, 
    process_return,

)

# LangGraph state schema
class AgentState(TypedDict):
    intent: str
    result: dict

INTENT_TO_TOOL = {
    "refund":      process_refund,
    "replacement": process_replacement,
    "return":      process_return,
}


def tool_node(state: AgentState) -> AgentState:
    """LangGraph node — selects and executes the correct tool based on intent."""
    intent = state["intent"]
    tool_func = INTENT_TO_TOOL.get(intent, process_refund)

    print(f"\n[LangGraph] Executing tool: {tool_func.name} for intent: {intent}")

    result = tool_func.invoke({"input_text": "execute"})

    return {"intent": intent, "result": result}


def get_agent(intent: str):
    """
    Builds and returns a compiled LangGraph graph.
    Gemini handles intent detection — LangGraph handles tool execution.
    """
    graph = StateGraph(AgentState)

    graph.add_node("tool_executor", tool_node)
    graph.set_entry_point("tool_executor")
    graph.add_edge("tool_executor", END)

    return graph.compile()