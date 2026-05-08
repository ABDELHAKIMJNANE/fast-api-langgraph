import logging
from datetime import datetime
from typing import Dict, Any
from app.graph.state import SREState
from app.services import database, notification

logger = logging.getLogger(__name__)

async def node_publish_results(state: SREState) -> Dict[str, Any]:
    """
    Finalizes the incident: Saves to Cosmos DB and sends notifications.
    """
    diagnostic_text = state.get("final_report", "No diagnostic generated")
    
    # ── Parse for UI Compatibility ──
    # We extract cause and solution from the text-based RCA
    cause_racine = "Diagnostic en cours..."
    solution = "Investigation manuelle requise."
    
    if "ROOT_CAUSE:" in diagnostic_text:
        cause_racine = diagnostic_text.split("ROOT_CAUSE:")[1].split("ROOT_CAUSE_CATEGORY:")[0].strip()
    if "REMEDIATION:" in diagnostic_text:
        solution = diagnostic_text.split("REMEDIATION:")[1].strip()

    diagnostic_dict = {
        "cause_racine": cause_racine,
        "solution": solution,
        "severite": state["severity"],
        "raw_report": diagnostic_text
    }
    
    # ── ① Save to Cosmos DB ──
    incident_doc = {
        "alert_name": state["alert_name"],
        "state": state["status"],
        "labels": state["raw_alert"].get("labels", {}),
        "message": state["raw_alert"].get("message", ""),
        "evidence_count": len(state.get("evidence", [])),
        "diagnostic": diagnostic_dict,
        "status": "pending_approval",
        "created_at": datetime.utcnow(),
        "graph_iterations": state.get("investigation_loop_count", 0)
    }
    
    incident_id = await database.insert_incident(incident_doc)
    
    # ── ② Send Notification ──
    # Extract short diagnostic for notification
    cause_racine = "Unknown"
    if "ROOT_CAUSE:" in diagnostic_text:
        cause_racine = diagnostic_text.split("ROOT_CAUSE:")[1].split("ROOT_CAUSE_CATEGORY:")[0].strip()
    
    await notification.send_alert_email(
        alert_name=state["alert_name"],
        pod=state["raw_alert"].get("labels", {}).get("pod", "unknown"),
        namespace=state["raw_alert"].get("labels", {}).get("namespace", "app-demo"),
        diagnostic={"cause_racine": cause_racine, "severite": state["severity"]}
    )
    
    print(f"--- PUBLISHER: Incident saved and notified (ID: {incident_id}) ---")
    
    return {
        "final_report": diagnostic_text # Final state pass-through
    }
