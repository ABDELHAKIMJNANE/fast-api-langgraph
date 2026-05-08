# 🤖 Architecture Agentique V7 — Assistant SRE

## 📌 Présentation
Cette version marque le passage d'une analyse linéaire à un **Agent Intelligent Cyclique** basé sur **LangGraph**. L'assistant est désormais capable d'investiguer, de s'auto-corriger et d'apprendre de chaque validation humaine.

## ⚙️ Workflow du Graphe (Processus)

1. **EXTRACT** : Normalisation de l'alerte Grafana (AKS/Namespace/Pod).
2. **ENRICH (Auto-Learning)** : Recherche de solutions validées dans **Cosmos DB**.
3. **PLAN** : L'IA génère des hypothèses basées sur l'alerte et l'historique.
4. **INVESTIGATE** : Appel dynamique aux outils (**Loki**, **Prometheus**).
   - *Spécificité* : Collecte des métriques **JVM** (Heap, GC) pour Spring Boot.
5. **SANITIZE** : Nettoyage Zero-Trust des données sensibles avant l'analyse.
6. **DIAGNOSE** : Analyse Root Cause (RCA) basée sur le **Runbook Expert**.
   - *Boucle* : Si le diagnostic est incomplet, le graphe repart à l'étape **PLAN**.
7. **PUBLISH** : Sauvegarde dans Cosmos DB et envoi de notification Teams/Email.

## 🛠️ Stack Technique
- **Framework** : FastAPI
- **Orchestrateur IA** : LangGraph
- **LLM** : Azure OpenAI (GPT-3.5/4)
- **Base de données** : Azure Cosmos DB (API MongoDB)
- **Observabilité** : Grafana Loki & Prometheus
- **Expertise métier** : Runbook dynamique (Angular / Spring Boot / AKS)

## 🔄 Boucle d'Apprentissage (Feedback Loop)
L'intelligence du système repose sur la validation humaine :
- L'agent propose un diagnostic.
- L'ingénieur SRE **approuve** via l'interface.
- Le backend **re-formule** la solution en un runbook propre.
- Ce runbook est stocké et devient la **référence prioritaire** pour la prochaine alerte identique.
