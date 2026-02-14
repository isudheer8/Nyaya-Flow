from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from brain.core.state import CaseState
import os

llm = ChatGroq(api_key=os.getenv("GROQ_API_KEY"), model="llama-3.3-70b-versatile")

def draft_agent(state: CaseState):
    print("✍️ Drafter is writing the document...")
    
    # It reads from the other agents' work!
    timeline = state.get("timeline", [])
    research = state.get("research_findings", [])
    
    prompt = f"""
    Write a 'Legal Notice for Breach of Contract' based on these facts:
    Timeline: {timeline}
    Precedents: {research}
    
    Keep it professional, aggressive, and cite the precedents found.
    """
    
    response = llm.invoke(prompt)
    
    return {
        "drafts": [{
            "doc_type": "Legal Notice",
            "content": response.content,
            "status": "Draft"
        }]
    }