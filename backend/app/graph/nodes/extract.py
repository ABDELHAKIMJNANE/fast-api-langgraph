from typing import Dict, Any
from app.graph.state import SREState

def node_extract_alert(state: SREState) -> Dict[str, Any]:
    """Parses the incoming Grafana webhook payload."""
    raw = state.get("raw_alert", {})
    
    # Use the root fields from AlertPayload first, fallback to labels
    alert_name = raw.get("alert_name") or raw.get("labels", {}).get("alertname", "Unknown Alert")
    severity = raw.get("labels", {}).get("severity", "medium")
    status = raw.get("status") or raw.get("state", "firing")
    
    # Attempt to find time window
    start_time = raw.get("startsAt")
    end_time = raw.get("endsAt")
    
    print(f"--- EXTRACTED ALERT: {alert_name} ({severity}) ---")
    
    return {
        "alert_name": alert_name,
        "severity": severity,
        "status": status,
        "incident_start_time": start_time,
        "incident_end_time": end_time,
        "raw_alert": raw,
        "investigation_loop_count": 0
    }

