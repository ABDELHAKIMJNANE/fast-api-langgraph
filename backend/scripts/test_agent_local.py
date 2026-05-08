import asyncio
import os
import sys
import traceback
from dotenv import load_dotenv

# Ajouter le chemin du backend pour l'import des modules
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from app.graph.main_graph import sre_graph
from app.models.webhook import AlertPayload
from app.services.database import connect_db, close_db


async def simulate_real_incident():
    """
    Simule un incident réel : Un Pod Spring Boot qui crash par OOM.
    """
    print("🚀 DÉMARRAGE DE LA SIMULATION : Incident Spring Boot OOMKilled")

    try:
        # Initialiser MongoDB car ce script ne passe pas par le startup FastAPI
        await connect_db()

        # 1. Payload simulant Grafana
        payload = {
            "alert_name": "OOMKilled",
            "state": "firing",
            "labels": {
                "pod": "spring-boot-api",
                "namespace": "app-demo",
                "severity": "critical",
                "app": "backend-api"
            },
            "message": "Memory limit reached: Container spring-boot-api consumed 512MiB and was terminated."
        }

        # 2. État Initial du Graphe
        initial_state = {
            "alert_name": payload["alert_name"],
            "severity": payload["labels"]["severity"],
            "status": payload["state"],
            "raw_alert": payload,
            "messages": [],
            "evidence": [],
            "hypotheses": [],
            "planned_actions": [],
            "root_cause": "",
            "root_cause_category": "unknown",
            "validated_claims": [],
            "non_validated_claims": [],
            "remediation_steps": [],
            "investigation_loop_count": 0,
            "is_sufficient": False,
            "final_report": ""
        }

        print("\n--- 🧠 EXÉCUTION DU GRAPHE AGENTIQUE ---")

        final_state = await sre_graph.ainvoke(initial_state)

        print("\n--- ✅ DIAGNOSTIC FINAL GÉNÉRÉ ---")
        print(final_state.get("final_report", "Aucun rapport généré"))

        print("\n--- 📊 RÉSUMÉ DES PREUVES COLLECTÉES ---")
        for ev in final_state.get("evidence", []):
            print(f"- Source: {ev['source']} | Taille: {len(str(ev['content']))} caractères")

        print(f"\n✅ Simulation terminée avec succès en {final_state['investigation_loop_count']} cycles.")

    except Exception as e:
        print(f"\n❌ Erreur lors de la simulation : {e}")
        traceback.print_exc()
        print("Vérifiez aussi MongoDB, Azure OpenAI et les données retournées par les nœuds du graphe.")

    finally:
        # Fermer proprement la connexion MongoDB
        await close_db()


if __name__ == "__main__":
    # Charger les variables d'env depuis .env si présent
    load_dotenv()
    asyncio.run(simulate_real_incident())
