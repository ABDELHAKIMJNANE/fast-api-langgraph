"""Webhook endpoint — Reçoit les alertes Grafana et lance la pipeline IA."""

import logging
from datetime import datetime

from fastapi import APIRouter, BackgroundTasks

from app.models.webhook import AlertPayload
from app.services import database, notification
from app.graph.main_graph import sre_graph

logger = logging.getLogger(__name__)
router = APIRouter()


async def process_alert(payload: AlertPayload) -> None:
    """
    Autonomous Agentic Pipeline.
    The graph nodes handle Enrichment, Investigation, Diagnosis, Storage, and Notification.
    """
    logger.info(f"🔄 Starting SRE Agent for: {payload.alert_name}")

    initial_state = {
        "alert_name": payload.alert_name,
        "severity": payload.labels.get("severity", "medium"),
        "status": payload.state,
        "raw_alert": payload.dict(),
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

    try:
        # The graph is now fully autonomous (includes Publish node)
        await sre_graph.ainvoke(initial_state)
        logger.info(f"✅ SRE Agent pipeline completed for {payload.alert_name}")

    except Exception as e:
        logger.error(f"❌ SRE Agent Critical Error: {e}")




@router.post("/webhook", status_code=202, tags=["Webhook"])
async def receive_webhook(
    payload: AlertPayload,
    background_tasks: BackgroundTasks,
) -> dict[str, str]:
    """
    Reçoit une alerte Grafana et lance le traitement en arrière-plan.

    Grafana a un timeout court (~5s). L'analyse IA prend 10-20s.
    On répond donc immédiatement 202 Accepted et on traite en background.
    """
    logger.info(f"📥 Webhook reçu : {payload.alert_name} — {payload.state}")
    background_tasks.add_task(process_alert, payload)
    return {"message": "Alerte reçue, traitement en cours"}
