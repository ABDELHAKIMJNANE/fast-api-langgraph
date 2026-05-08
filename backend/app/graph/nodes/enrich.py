from typing import Dict, Any
from app.graph.state import SREState
from app.services import database

async def node_enrich_with_history(state: SREState) -> Dict[str, Any]:
    """
    Auto-Learning: Searches Cosmos DB for similar past incidents to provide context.
    """
    alert_name = state.get("alert_name")
    
    print(f"--- AUTO-LEARNING: Searching for past occurrences of {alert_name} ---")
    
    past_incident = await database.find_past_incident(alert_name)
    
    past_context = ""
    if past_incident:
        # Get the solution validated by an engineer or the previous diagnostic
        past_solution = past_incident.get("validated_solution") or past_incident.get("diagnostic", {}).get("solution")
        if past_solution:
            past_context = f"\nPAST INCIDENT CONTEXT (Similar incident solved previously):\n> {past_solution}\n"

    return {
        "evidence": [{"source": "auto_learning", "content": past_context}] if past_context else []
    }
