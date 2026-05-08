import logging
import httpx
from langchain_core.tools import tool
from app.config import settings

logger = logging.getLogger(__name__)

@tool
async def get_loki_logs(pod: str, namespace: str = "app-demo", limit: int = 100, since: str = "30m") -> str:
    """
    Fetch logs from Grafana Loki for a specific Kubernetes pod.
    Useful for investigating application errors, crashes, or OOM events.
    
    Args:
        pod: Name of the pod.
        namespace: Kubernetes namespace (default: app-demo).
        limit: Max number of log lines to retrieve.
        since: Time window (e.g., '30m', '1h', '2h').
    """
    query = f'{{namespace="{namespace}", pod="{pod}"}}'
    url = f"{settings.loki_url}/loki/api/v1/query_range"
    params = {"query": query, "limit": limit, "since": since}

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()

        data = response.json()
        logs = []
        results = data.get("data", {}).get("result", [])
        for stream in results:
            for _timestamp, line in stream.get("values", []):
                logs.append(line)

        if not logs:
            return f"No logs found for pod {pod} in the last {since}."
            
        return "\n".join(logs)

    except Exception as e:
        logger.error(f"Error fetching logs from Loki: {e}")
        return f"Error connecting to Loki: {str(e)}"
