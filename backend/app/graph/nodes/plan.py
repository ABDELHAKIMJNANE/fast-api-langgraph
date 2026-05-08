from typing import Dict, Any
from langchain_openai import AzureChatOpenAI

from app.graph.state import SREState
from app.graph.nodes.prompt_builder import build_planning_prompt
from app.config import settings


async def node_plan_actions(state: SREState) -> Dict[str, Any]:
    """Uses LLM to generate investigation hypotheses based on the alert."""

    llm = AzureChatOpenAI(
        azure_deployment=settings.openai_deployment,
        api_key=settings.openai_api_key,
        azure_endpoint=settings.openai_endpoint,
        api_version=settings.openai_api_version,
        temperature=0.2,
    )

    alert_name = state.get("alert_name", "Unknown")
    print(f"--- PLANNING: Generating hypotheses for {alert_name} ---")
    prompt = build_planning_prompt(state)
    response = await llm.ainvoke(prompt)

    return {
        "messages": [response],
        "investigation_loop_count": state.get("investigation_loop_count", 0) + 1,
    }