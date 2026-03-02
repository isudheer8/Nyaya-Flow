from langgraph.graph import StateGraph, END
from brain.core.state import CaseState

# Import your new modular agents
from brain.agents.timeline.timeline import timeline_agent 
from brain.agents.researcher.researcher import research_agent
from brain.agents.drafter.drafter import draft_agent

print("🧠 Booting up Nyaya-Graph Orchestrator...")

# 1. Initialize Graph with our State
workflow = StateGraph(CaseState)

# 2. Add Nodes (The Workers)
workflow.add_node("timeline", timeline_agent)
workflow.add_node("research", research_agent)
workflow.add_node("draft", draft_agent)

# 3. Define the Flow (Sequential Pipeline)
# The Flow: Extract Facts -> Find Precedents -> Write the Notice
workflow.set_entry_point("timeline")
workflow.add_edge("timeline", "research")
workflow.add_edge("research", "draft")
workflow.add_edge("draft", END)

# 4. Compile the Brain
app = workflow.compile()

if __name__ == "__main__":
    # Local Test Run 
    print("🚀 Running local graph test...")
    
    # We now pass 'case_id' instead of raw emails. 
    # (Put a real case_id string here if you run this file directly from the terminal)
    initial_state = {
        "user_query": "contract breach delay penalty in Indian law",
        "case_id": None 
    }
    
    try:
        result = app.invoke(initial_state)
        print("\n--- 📜 FINAL GENERATED DRAFT ---\n")
        if "drafts" in result and result["drafts"]:
            print(result["drafts"][0]["content"])
        else:
            print("No draft generated.")
    except Exception as e:
        print(f"❌ Graph Execution Failed: {e}")