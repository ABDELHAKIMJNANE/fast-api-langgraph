import logging
import httpx
from langchain_core.tools import tool
from app.config import settings

logger = logging.getLogger(__name__)

@tool
async def get_prometheus_metrics(pod: str, namespace: str = "app-demo") -> str:
    """
    Fetch SRE metrics from Prometheus for a specific pod.
    Includes K8s level (CPU/RAM) and JVM level (Heap/GC) if available for Spring Boot.
    
    Args:
        pod: Name of the pod.
        namespace: Kubernetes namespace.
    """
    base_url = f"{settings.prometheus_url}/api/v1/query"
    
    # Mix of K8s metrics and common Spring Boot/JVM metrics
    queries = {
        "container_memory": f'container_memory_usage_bytes{{pod="{pod}",namespace="{namespace}"}}',
        "container_cpu": f'container_cpu_usage_seconds_total{{pod="{pod}",namespace="{namespace}"}}',
        "k8s_restarts": f'kube_pod_container_status_restarts_total{{pod="{pod}",namespace="{namespace}"}}',
        "jvm_heap_used": f'jvm_memory_used_bytes{{pod="{pod}",area="heap"}}',
        "jvm_gc_pause": f'sum(rate(jvm_gc_pause_seconds_sum{{pod="{pod}"}}[5m]))',
        "hikari_active_conns": f'hikaricp_connections_active{{pod="{pod}"}}'
    }

    results_summary = []
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            for metric_name, query in queries.items():
                try:
                    response = await client.get(base_url, params={"query": query})
                    if response.status_code == 200:
                        data = response.json()
                        results = data.get("data", {}).get("result", [])
                        if results:
                            value = results[0].get("value", [None, "0"])[1]
                            # Formattage lisible
                            if "memory" in metric_name or "heap" in metric_name:
                                val_mi = float(value) / (1024 * 1024)
                                results_summary.append(f"- {metric_name}: {val_mi:.1f} MiB")
                            elif "cpu" in metric_name or "gc" in metric_name:
                                results_summary.append(f"- {metric_name}: {float(value):.3f}s")
                            else:
                                results_summary.append(f"- {metric_name}: {value}")
                except Exception:
                    continue # On ignore si une métrique spécifique (ex: JVM) n'existe pas pour ce pod

        if not results_summary:
            return f"No metrics found for pod {pod}."

        return "METRICS COLLECTED:\n" + "\n".join(results_summary)

    except Exception as e:
        logger.error(f"Error fetching metrics from Prometheus: {e}")
        return f"Error connecting to Prometheus: {str(e)}"
