from typing import Dict, Any, List
from app.graph.state import SREState
from app.graph.tools.loki import get_loki_logs
from app.graph.tools.prometheus import get_prometheus_metrics

async def node_investigate(state: SREState) -> Dict[str, Any]:
    """
    Executes tools (Loki, Prometheus) to gather evidence.
    """
    labels = state["raw_alert"].get("labels", {})
    pod = labels.get("pod")
    namespace = labels.get("namespace", "app-demo")
    
    evidence: List[Dict[str, Any]] = []
    
    if pod:
        print(f"--- INVESTIGATE: Fetching logs and metrics for pod {pod} ---")
        # Fetch Logs
        logs = await get_loki_logs.ainvoke({"pod": pod, "namespace": namespace})
        evidence.append({"source": "loki", "content": logs})
        
        # Fetch Metrics
        metrics = await get_prometheus_metrics.ainvoke({"pod": pod, "namespace": namespace})
        evidence.append({"source": "prometheus", "content": metrics})
    else:
        print("--- INVESTIGATE: No pod found, skipping tool execution ---")
        evidence.append({"source": "system", "content": "No pod label found in alert. Cannot fetch logs/metrics."})

    return {
        "evidence": evidence
    }
