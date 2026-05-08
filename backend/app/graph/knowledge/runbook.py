from typing import Dict, Optional

# --- PROFESSIONAL SRE KNOWLEDGE BASE (OpenSRE Inspired) ---
# Adapté pour : Frontend (Angular), Backend (Spring Boot), Infra (AKS/MySQL)

SRE_DIRECTIVES = {
    "KUBERNETES_WORKLOAD": """
    **Directive K8s (AKS/Workload):**
    - SYMPTÔME vs CAUSE : Distinguer le plantage du Pod (symptôme) de l'erreur JVM/App (cause).
    - OOMKILLED (Java) : Vérifier si `Xmx` (Heap) est trop proche de la limite K8s RAM. Si la RAM K8s est saturée mais la Heap est libre, chercher une fuite de mémoire 'Off-Heap' ou un dépassement de 'Metaspace'.
    - LIVENESS/READINESS : Si le Pod redémarre sans erreur app, vérifier si le endpoint Spring Boot `/actuator/health` répond dans les temps.
    """,
    
    "DATABASE_SPRING_BOOT": """
    **Directive Database (HikariCP / MySQL):**
    - HIKARICP POOL : Si les logs Spring Boot affichent 'Connection is not available, request timed out', la cause est la saturation du pool HikariCP (épuisement local) ou de MySQL (épuisement distant).
    - TRANSACTION LOCKS : Chercher des transactions Spring Boot `@Transactional` trop longues qui bloquent les ressources DB.
    """,
    
    "SPRING_BOOT_PERFORMANCE": """
    **Directive Backend (Spring Boot/JVM):**
    - JVM GC PAUSES : Si la latence explose périodiquement, vérifier le temps passé en Garbage Collection (via métriques JMX/Prometheus).
    - THREAD POOL : Si l'app est lente mais le CPU est bas, vérifier la saturation du pool de Threads (Tomcat/Undertow).
    - STACKTRACES : Analyser les 'Nested RuntimeException' pour remonter à la cause profonde (souvent liée à un service externe ou DB).
    """,
    
    "ANGULAR_FRONTEND": """
    **Directive Frontend (Angular/Nginx):**
    - CLIENT-SIDE ERRORS : Distinguer les erreurs 4xx (souvent liées à Angular/utilisateur) des erreurs 5xx (Backend Spring Boot).
    - STATIC CONTENT : Si Angular ne se charge pas, vérifier les logs du serveur (Nginx/Apache) servant les fichiers statiques dans le conteneur frontend.
    - CORS ISSUES : Si les requêtes échouent avec 'CORS policy', vérifier la configuration Spring Security du backend.
    """
}

class ProfessionalRunbook:
    """Orchestrateur de connaissances SRE professionnelles adapté Java/Angular."""
    
    @staticmethod
    def get_expert_instructions(alert_name: str) -> str:
        alert = alert_name.upper()
        instructions = []
        
        # Sélection intelligente
        if any(k in alert for k in ["DB", "SQL", "HIKARI", "CONN", "DATABASE"]):
            instructions.append(SRE_DIRECTIVES["DATABASE_SPRING_BOOT"])
        
        if any(k in alert for k in ["POD", "KUBE", "OOM", "AKS", "RESTART"]):
            instructions.append(SRE_DIRECTIVES["KUBERNETES_WORKLOAD"])
            
        if any(k in alert for k in ["SPRING", "JAVA", "BOOT", "GC", "THREAD", "LATENCY"]):
            instructions.append(SRE_DIRECTIVES["SPRING_BOOT_PERFORMANCE"])
            
        if any(k in alert for k in ["ANGULAR", "FRONT", "UI", "WEB", "HTTP"]):
            instructions.append(SRE_DIRECTIVES["ANGULAR_FRONTEND"])
            
        if not instructions:
            return "Appliquer les principes SRE généraux : Analyser la Heap JVM, vérifier les logs Spring Boot et les métriques de ressources AKS."

        return "\n".join(instructions)

    @staticmethod
    def get_output_standard() -> str:
        return """
        Le rapport doit respecter ce standard professionnel :
        1. VALIDATED_CLAIMS : Citer Logs Loki (Spring Boot/Nginx) ou Metrics Prometheus (JVM/Pod).
        2. CAUSAL_CHAIN : Trigger -> Impact JVM/Hikari -> Symptôme K8s/Alerte.
        3. REMEDIATION : Préciser si l'action est au niveau du code (Spring), du manifest (AKS) ou de la config (MySQL).
        """

def get_professional_guidelines(alert_name: str) -> str:
    rb = ProfessionalRunbook()
    return f"""
### DIRECTIVES EXPERTES SRE (ANGULAR/SPRING BOOT/AKS) :
{rb.get_expert_instructions(alert_name)}

### STANDARD DE QUALITÉ RCA :
{rb.get_output_standard()}
"""
