from app.graph.state import SREState
from app.graph.knowledge.runbook import get_professional_guidelines

def build_planning_prompt(state: SREState) -> str:
    """Builds the prompt for the 'Planner' node to generate hypotheses."""
    return f"""You are a Senior SRE. Analyze the following alert and propose 2-3 specific hypotheses for the root cause.
    
ALERT: {state['alert_name']}
SEVERITY: {state['severity']}
MESSAGE: {state['raw_alert'].get('message', 'N/A')}
POD: {state['raw_alert'].get('labels', {}).get('pod', 'unknown')}

For each hypothesis, specify which tools (Loki logs or Prometheus metrics) should be used to validate it.
Output your reasoning clearly."""

def build_diagnosis_prompt(state: SREState) -> str:
    """
    Expert SRE Prompt Builder inspired by OpenSRE.
    Integrates advanced rules and professional project guidelines.
    """
    evidence_text = "\n".join([str(e) for e in state['evidence']])
    runbook_text = get_professional_guidelines(state['alert_name'])
    
    prompt = f"""You are an expert SRE performing Root Cause Analysis (RCA).
    
OBJECTIVE:
Produce an evidence-grounded RCA. Separate facts from inferences.

--- PROFESSIONAL GUIDELINES & PROCEDURES ---
{runbook_text}

--- EVIDENCE COLLECTED ---
{evidence_text}

--- EXPERT SRE DIRECTIVES ---

**1. Database Resource Exhaustion vs CPU Saturation:**
- Connection pool leaks (exhausting `max_connections`) are a `resource_exhaustion` root cause. High CPU is often just a secondary symptom of accumulated idle sessions.
- If connections are near 100%, the root cause is connection exhaustion, not CPU saturation.
- Storage exhaustion (FreeStorageSpace near 0) blocks all writes.

**2. Kubernetes Workload Failures:**
- SYMPTOM: The Pod/Deployment entered a failed state.
- ROOT CAUSE: The underlying reason (e.g., OOMKilled = Memory Leak or Limit too low).
- Image/dependency issues: crash loop due to missing env vars or config.

**3. Anti-Bias Rules:**
- Ground every claim in the telemetry provided. Do NOT fabricate metrics.
- If data is missing, state: "Evidence missing for [X]".

OUTPUT FORMAT:
ROOT_CAUSE: <1-2 sentences>
ROOT_CAUSE_CATEGORY: <configuration_error | code_defect | resource_exhaustion | infrastructure | unknown>
VALIDATED_CLAIMS:
- <fact> [source: <loki/prometheus>]
NON_VALIDATED_CLAIMS:
- <inference>
REMEDIATION:
- <step 1>
- <step 2>
"""
    return prompt
