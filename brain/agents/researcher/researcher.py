from duckduckgo_search import DDGS
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from brain.core.state import CaseState
import os

# Initialize LLM (Using the new fast model)
llm = ChatGroq(model="llama-3.3-70b-versatile")

def research_agent(state: CaseState):
    print("⚖️ Researcher is looking for precedents (Direct Mode)...")
    
    # Get the user query or default to a generic legal search
    query = state.get("user_query", "breach of contract force majeure india")
    search_query = f"Indian Supreme Court judgments on {query}"
    
    # --- 1. SEARCH (Directly using the library) ---
    raw_results = []
    try:
        # We use the DDGS context manager for safety
        with DDGS() as ddgs:
            # Get top 5 results
            results = list(ddgs.text(search_query, max_results=5))
            
            # Format them for the AI
            for r in results:
                raw_results.append(f"Title: {r['title']}\nLink: {r['href']}\nSnippet: {r['body']}")
                
    except Exception as e:
        print(f"⚠️ Search failed: {e}")
        # Fallback dummy data so the app doesn't crash
        raw_results = ["Unable to access search. Please rely on internal documents."]

    # --- 2. EXTRACT (AI Processing) ---
    system_prompt = """
    You are a legal researcher. Analyze the search results and extract relevant case citations.
    Return a JSON list of objects with keys: case_name, year, relevance, source_link.
    If no specific cases are found, return an empty list [].
    """
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("user", f"Search Results:\n{str(raw_results)}")
    ])
    
    chain = prompt | llm | JsonOutputParser()
    
    try:
        findings = chain.invoke({})
        return {"research_findings": findings}
    except Exception as e:
        print(f"❌ Research AI Error: {e}")
        return {"research_findings": []}