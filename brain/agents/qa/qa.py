import os
from pathlib import Path
from dotenv import load_dotenv

# 1. FORCE LOAD .env
root_dir = Path(__file__).resolve().parent.parent.parent.parent
env_path = root_dir / ".env"
load_dotenv(dotenv_path=env_path)

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from supabase.client import Client, create_client
from fastembed import TextEmbedding

# 2. Setup Clients
supabase_url = os.getenv("SUPABASE_URL")
supabase_key = os.getenv("SUPABASE_KEY")

if not supabase_url or not supabase_key:
    raise ValueError(f"❌ Could not find Supabase keys! Looked in: {env_path}")

supabase = create_client(supabase_url, supabase_key)

# We use the raw embedding model directly (No LangChain wrapper)
embedding_model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
llm = ChatGroq(model="llama-3.3-70b-versatile")

def retrieve(query, case_id=None):
    """
    Directly calls Supabase RPC function. No LangChain wrapper = No Errors.
    Now supports filtering by case_id.
    """
    try:
        # 1. Turn question into numbers (Vector)
        query_vector = list(embedding_model.embed(query))[0].tolist()
        
        # 2. Build the RPC parameters
        rpc_params = {
            "query_embedding": query_vector,
            "match_threshold": 0.5, 
            "match_count": 5
        }
        
        # Add the filter if a case_id was passed down
        if case_id:
            rpc_params["filter_case_id"] = case_id
        
        # 3. Call the database function we wrote in SQL
        response = supabase.rpc("match_document_chunks", rpc_params).execute()
        
        # 4. Extract text from results
        context_text = "\n\n".join([doc['content'] for doc in response.data])
        return context_text if context_text else "No relevant documents found."
        
    except Exception as e:
        print(f"❌ Retrieval Error: {e}")
        return ""

def qa_agent(state):
    print("🤔 Q&A Agent is thinking (Direct Drive Mode)...")
    question = state.get("user_query")
    case_id = state.get("case_id") # NEW: Extract the active case ID
    
    if not question:
        return {"qa_history": []}

    # 1. Retrieve Context (Pass the case_id down)
    context = retrieve(question, case_id)
    
    # 2. The Prompt
    template = """
    You are a legal assistant. Answer based on the Context below.
    
    Context:
    {context}
    
    Question: {question}
    
    Answer:
    """
    
    prompt = ChatPromptTemplate.from_template(template)
    
    # 3. The Chain
    chain = prompt | llm | StrOutputParser()
    
    try:
        answer = chain.invoke({"context": context, "question": question})
        
        return {
            "qa_history": [{
                "question": question,
                "answer": answer,
                "sources": ["Supabase Direct RPC"]
            }]
        }
    except Exception as e:
        print(f"❌ Generation Error: {e}")
        return {"qa_history": []}