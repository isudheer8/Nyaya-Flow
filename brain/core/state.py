from typing import TypedDict, List, Dict, Any

class CaseState(TypedDict):
    user_query: str
    case_id: str
    timeline: List[Dict[str, Any]]
    research_findings: List[Dict[str, Any]]
    drafts: List[Dict[str, Any]]