from langgraph.graph import StateGraph, END
from brain.core.state import CaseState

# Import your new modular agents
from brain.agents.timeline.timeline import timeline_agent # You need to create this file from old nodes.py
from brain.agents.researcher.researcher import research_agent
from brain.agents.drafter.drafter import draft_agent
from brain.agents.qa.qa import qa_agent

# 1. Initialize
workflow = StateGraph(CaseState)

# 2. Add Nodes
workflow.add_node("timeline_agent", timeline_agent)
workflow.add_node("research_agent", research_agent)
workflow.add_node("draft_agent", draft_agent)
workflow.add_node("qa_agent", qa_agent)

# 3. Define the Flow (Parallel Processing)
# Start -> (Timeline AND Research) -> Draft -> End
workflow.set_entry_point("timeline_agent") 

# This creates a parallel branch
workflow.add_edge("timeline_agent", "draft_agent")
workflow.add_node("research_start", research_agent) # Hack for parallel start in simple graphs
workflow.set_entry_point("research_agent")
workflow.add_edge("research_agent", "draft_agent")
workflow.add_edge("timeline", "qa_agent")
workflow.add_edge("qa_agent", "draft")

# Better Pattern: Use a "Supervisor" node to fan-out. 
# For now, let's keep it simple: Timeline -> Research -> Draft (Sequential for safety)
workflow = StateGraph(CaseState)
workflow.add_node("timeline", timeline_agent)
workflow.add_node("research", research_agent)
workflow.add_node("draft", draft_agent)

workflow.set_entry_point("timeline")
workflow.add_edge("timeline", "research")
workflow.add_edge("research", "draft")
workflow.add_edge("draft", END)

app = workflow.compile()

if __name__ == "__main__":
    # Test Run
    initial = {
        "raw_emails": [{"timestamp": "2024-01-01", "subject": "Delay", "id": "1"}], # Dummy data
        "user_query": "contract breach delay penalty"
    }
    result = app.invoke(initial)
    print(result["drafts"][0]["content"])