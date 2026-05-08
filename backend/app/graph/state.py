import operator
from typing import Annotated, Any, Dict, List, Optional
from typing_extensions import TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

def merge_results_reducer(
    existing: List[Dict[str, Any]] | None, new: List[Dict[str, Any]] | None
) -> List[Dict[str, Any]]:
    """Reducer for combining evidence from multiple nodes or iterations."""
    if not existing:
        return new or []
    if not new:
        return existing
    return existing + new

class SREState(TypedDict):
    """Unified state for the Agentic SRE Assistant."""
    
    # --- Input Context ---
    alert_name: str
    severity: str
    status: str
    raw_alert: Dict[str, Any]
    incident_start_time: Optional[str]
    incident_end_time: Optional[str]
    
    # --- Reasoning Memory ---
    # add_messages appends to the conversation history
    messages: Annotated[list[BaseMessage], add_messages]
    
    # --- Investigation State ---
    hypotheses: List[str]
    planned_actions: List[str]
    
    # --- Evidence (Logs, Metrics, etc.) ---
    # merge_results_reducer accumulates evidence over loops
    evidence: Annotated[List[Dict[str, Any]], merge_results_reducer]
    
    # --- Analysis & RCA ---
    root_cause: str
    root_cause_category: str  # configuration_error, code_defect, resource_exhaustion, etc.
    validated_claims: List[Dict[str, Any]]
    non_validated_claims: List[Dict[str, Any]]
    remediation_steps: List[str]
    
    # --- Flow Control ---
    investigation_loop_count: int
    is_sufficient: bool  # True if evidence supports a definitive RCA
    
    # --- Output ---
    final_report: str
