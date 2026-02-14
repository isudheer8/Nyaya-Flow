from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from brain.core.state import CaseState, TimelineEvent
import os

# Initialize LLM
llm = ChatGroq(model="llama-3.3-70b-versatile")

def timeline_agent(state: CaseState):
    print("⏳ Timeline Agent is working...")
    
    # If we have no emails, return empty to prevent crash
    emails = state.get("raw_emails", [])
    if not emails:
        return {"timeline": []}

    system_prompt = """
    You are an expert legal analyst. 
    Extract a chronological timeline from the provided emails.
    Return a JSON list of objects with keys: date, time, description, source, contradiction (boolean).
    """
    
    user_prompt = f"Analyze these emails: {str(emails)}"
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("user", user_prompt)
    ])
    
    chain = prompt | llm | JsonOutputParser()
    
    try:
        events = chain.invoke({})
        # Ensure the AI returns a list
        if isinstance(events, list):
            return {"timeline": events}
        return {"timeline": []}
        
    except Exception as e:
        print(f"❌ Timeline Error: {e}")
        return {"timeline": []}