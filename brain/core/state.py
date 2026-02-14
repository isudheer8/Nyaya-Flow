from typing import TypedDict, List, Annotated
import operator

# --- 1. Sub-Models (The "Lego Bricks") ---

class TimelineEvent(TypedDict):
    date: str
    time: str
    description: str
    source: str
    contradiction: bool

class LegalCitation(TypedDict):
    case_name: str
    year: str
    relevance: str
    source_link: str

class DraftDocument(TypedDict):
    doc_type: str
    content: str
    status: str

class QAResult(TypedDict):
    question: str
    answer: str
    sources: List[str]

# --- 2. The Main State (The "Case File") ---

class CaseState(TypedDict):
    # INPUTS
    user_query: str
    raw_emails: List[dict]
    raw_documents: List[dict]
    
    # OUTPUTS (Aggregated by Agents)
    # We use 'operator.add' to append new items instead of overwriting
    timeline: Annotated[List[TimelineEvent], operator.add]
    research_findings: Annotated[List[LegalCitation], operator.add]
    drafts: Annotated[List[DraftDocument], operator.add]
    qa_history: Annotated[List[QAResult], operator.add]
    
    # META
    next_step: str