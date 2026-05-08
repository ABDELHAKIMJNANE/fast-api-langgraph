from typing import Dict, Any
from langchain_openai import AzureChatOpenAI

from app.graph.state import SREState
from app.graph.nodes.prompt_builder import build_diagnosis_prompt
from app.config import settings


async def node_diagnose(state: SREState) -> Dict[str, Any]:
    """Analyzes gathered evidence to produce the final Root Cause Analysis."""

    llm = AzureChatOpenAI(
        azure_deployment=settings.openai_deployment,
        api_key=settings.openai_api_key,
        azure_endpoint=settings.openai_endpoint,
        api_version=settings.openai_api_version,
        temperature=0.1,
    )

    print("--- DIAGNOSING: Analyzing evidence and generating RCA ---")
    prompt = build_diagnosis_prompt(state)
    response = await llm.ainvoke(prompt)
    content = response.content

    is_sufficient = "ROOT_CAUSE:" in content and "Evidence missing" not in content

    return {
        "final_report": content,
        "is_sufficient": is_sufficient,
        "messages": [response],
    }