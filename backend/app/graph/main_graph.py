from langgraph.graph import StateGraph, END
from app.graph.state import SREState
from app.graph.nodes.extract import node_extract_alert
from app.graph.nodes.enrich import node_enrich_with_history
from app.graph.nodes.plan import node_plan_actions
from app.graph.nodes.investigate import node_investigate
from app.graph.nodes.sanitize import node_sanitize_evidence
from app.graph.nodes.diagnose import node_diagnose
from app.graph.nodes.publish import node_publish_results

def should_continue(state: SREState):
    """Router to decide if we need another loop of investigation or move to publishing."""
    if state["is_sufficient"] or state["investigation_loop_count"] >= 3:
        return "publish"
    return "plan"

def build_sre_graph():
    """Wires the SRE Agent nodes into a professional LangGraph pipeline."""
    workflow = StateGraph(SREState)

    # Add Nodes
    workflow.add_node("extract", node_extract_alert)
    workflow.add_node("enrich", node_enrich_with_history)
    workflow.add_node("plan", node_plan_actions)
    workflow.add_node("investigate", node_investigate)
    workflow.add_node("sanitize", node_sanitize_evidence)
    workflow.add_node("diagnose", node_diagnose)
    workflow.add_node("publish", node_publish_results)

    # Define Edges
    workflow.set_entry_point("extract")
    workflow.add_edge("extract", "enrich")
    workflow.add_edge("enrich", "plan")
    workflow.add_edge("plan", "investigate")
    workflow.add_edge("investigate", "sanitize")
    workflow.add_edge("sanitize", "diagnose")

    # Conditional Routing
    workflow.add_conditional_edges(
        "diagnose",
        should_continue,
        {
            "publish": "publish",
            "plan": "plan"
        }
    )

    workflow.add_edge("publish", END)

    return workflow.compile()

# Compiled graph singleton
sre_graph = build_sre_graph()
