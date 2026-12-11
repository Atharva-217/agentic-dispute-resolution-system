# tools/langchain_tools.py

from langchain_core.tools import tool                      # FIX: decorator-based, works in v1
from agents.refund_agent import RefundAgent
from agents.replacement_agent import ReplacementAgent
from agents.return_agent import ReturnAgent

_refund_agent      = RefundAgent()
_replacement_agent = ReplacementAgent()
_return_agent      = ReturnAgent()

CURRENT_ORDER = None


def _safe_dict(result) -> dict:
    if isinstance(result, dict):
        return result
    try:
        return vars(result)
    except TypeError:
        return {"decision": "Unknown", "reason": str(result), "action_taken": ""}


@tool
def process_refund(input_text: str) -> dict:
    """Process a refund request for the current order."""
    return _safe_dict(_refund_agent.process(CURRENT_ORDER))


@tool
def process_replacement(input_text: str) -> dict:
    """Process a replacement request for the current order."""
    return _safe_dict(_replacement_agent.process(CURRENT_ORDER))


@tool
def process_return(input_text: str) -> dict:
    """Process a return request for the current order."""
    return _safe_dict(_return_agent.process(CURRENT_ORDER))


TOOLS = [process_refund, process_replacement, process_return]