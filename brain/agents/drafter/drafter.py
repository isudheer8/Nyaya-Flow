from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from brain.core.state import CaseState

llm = ChatGroq(model="llama-3.3-70b-versatile")

def draft_agent(state: CaseState):
    print("📝 Drafter Agent is writing the legal notice...")
    query = state.get("user_query", "Draft a legal summary")
    timeline = state.get("timeline", [])
    research = state.get("research_findings", [])
    
    prompt = ChatPromptTemplate.from_template("""
    You are a Senior Legal Associate. Draft a professional legal notice or memo based on the following:
    
    Objective: {query}
    
    Case Timeline: 
    {timeline}
    
    Relevant Case Law (Precedents): 
    {research}
    
    Instructions:
    - Format nicely in Markdown.
    - Be authoritative and formal.
    - Cite the precedents naturally in the argument.
    """)
    
    chain = prompt | llm | StrOutputParser()
    try:
        draft = chain.invoke({"query": query, "timeline": timeline, "research": research})
        return {"drafts": [{"content": draft}]}
    except Exception as e:
        print(f"❌ Drafter Error: {e}")
        return {"drafts": [{"content": "Drafting failed due to an error."}]}