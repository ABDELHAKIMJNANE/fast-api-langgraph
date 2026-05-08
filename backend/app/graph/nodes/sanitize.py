from typing import Dict, Any, List
from app.graph.state import SREState
from app.services.sanitizer import sanitize_text

def node_sanitize_evidence(state: SREState) -> Dict[str, Any]:
    """
    Zero-Trust Security: Masks sensitive data (IPs, Tokens, Secrets) in all gathered evidence.
    """
    evidence = state.get("evidence", [])
    cleaned_evidence: List[Dict[str, Any]] = []
    
    for entry in evidence:
        content = entry.get("content", "")
        if isinstance(content, str):
            cleaned_content = sanitize_text(content)
            cleaned_evidence.append({**entry, "content": cleaned_content})
        else:
            cleaned_evidence.append(entry)
            
    print(f"--- SANITIZER: Cleaned {len(cleaned_evidence)} evidence sources ---")
    
    return {
        "evidence": cleaned_evidence
    }
