from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from brain.core.state import CaseState

# Re-use our robust database search!
from brain.agents.qa.qa import retrieve 

llm = ChatGroq(model="llama-3.3-70b-versatile")

def timeline_agent(state: CaseState):
    print("⏳ Timeline Agent is extracting chronologies...")
    case_id = state.get("case_id")
    
    # 1. Ask the database for anything related to dates/events in this case
    context = retrieve("Extract all dates, timestamps, events, and deadlines.", case_id)
    
    # 2. Force the AI to format it as JSON
    prompt = ChatPromptTemplate.from_template("""
    You are a legal chronology expert. Extract a timeline of events from the case evidence.
    Return ONLY a JSON list of objects with 'date' and 'event' keys.
    If no dates are found, return an empty list [].
    
    Evidence Context: 
    {context}
    """)
    
    chain = prompt | llm | JsonOutputParser()
    try:
        timeline = chain.invoke({})
        return {"timeline": timeline}
    except Exception as e:
        print(f"❌ Timeline Error: {e}")
        return {"timeline": [{"date": "Unknown", "event": "Failed to extract timeline."}]}