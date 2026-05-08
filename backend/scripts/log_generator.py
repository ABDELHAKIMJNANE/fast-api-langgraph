import time
import random
import requests
import logging
from prometheus_client import start_http_server, Gauge, Counter

# Configuration
LOKI_URL = "http://loki:3100/loki/api/v1/push"
METRICS_PORT = 8080

# Définition des métriques simulées
JVM_HEAP = Gauge('jvm_memory_used_bytes', 'JVM Heap usage', ['pod', 'area'])
GC_PAUSE = Counter('jvm_gc_pause_seconds_sum', 'Total GC pause time', ['pod'])
HIKARI_CONNS = Gauge('hikaricp_connections_active', 'Active DB connections', ['pod'])
K8S_RESTARTS = Gauge('kube_pod_container_status_restarts_total', 'Pod restarts', ['pod', 'namespace'])

def push_to_loki(line, labels):
    """Envoie une ligne de log vers Loki."""
    payload = {
        "streams": [
            {
                "stream": labels,
                "values": [[str(int(time.time() * 1e9)), line]]
            }
        ]
    }
    try:
        requests.post(LOKI_URL, json=payload, timeout=2)
    except:
        pass

def simulate_behavior():
    print(f"🚀 Générateur SRE démarré sur le port {METRICS_PORT}...")
    start_http_server(METRICS_PORT)
    
    pods = [
        {"name": "spring-boot-api", "ns": "app-demo", "type": "java"},
        {"name": "angular-ui", "ns": "app-demo", "type": "web"}
    ]

    while True:
        for pod in pods:
            # ── Simulation Métriques ──
            if pod["type"] == "java":
                # Simulation d'une consommation de RAM qui monte doucement
                heap_val = 256 * 1024 * 1024 + random.randint(0, 100 * 1024 * 1024)
                JVM_HEAP.labels(pod=pod["name"], area="heap").set(heap_val)
                HIKARI_CONNS.labels(pod=pod["name"]).set(random.randint(5, 15))
            
            K8S_RESTARTS.labels(pod=pod["name"], namespace=pod["ns"]).set(0)

            # ── Simulation Logs ──
            if random.random() < 0.05: # 5% de chance d'erreur
                if pod["type"] == "java":
                    log = "ERROR [http-nio-8080-exec-1] o.h.engine.jdbc.spi.SqlExceptionHelper : HikariPool-1 - Connection is not available, request timed out."
                else:
                    log = "ERROR [nginx] 504 Gateway Timeout on /api/v1/orders"
                severity = "error"
            else:
                log = f"INFO [{pod['name']}] Processing request {random.randint(1000,9999)}"
                severity = "info"

            push_to_loki(log, {"pod": pod["name"], "namespace": pod["ns"], "severity": severity})
        
        time.sleep(2)

if __name__ == "__main__":
    simulate_behavior()
