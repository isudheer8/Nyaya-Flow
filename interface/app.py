import streamlit as st
import os
import tempfile
import sys
from pathlib import Path

# 1. Connect UI to Brain
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from brain.core.librarian import ingest_document
from brain.agents.qa.qa import qa_agent
from brain.main import app as brain_app # The main graph

st.set_page_config(page_title="Nyaya-Graph 2.0", layout="wide", page_icon="⚖️")

# --- HEADER ---
st.title("⚖️ Nyaya-Graph: AI Legal Associate")
st.markdown("### The 'Vibe Coding' Edition")

# --- SIDEBAR: Evidence Vault ---
with st.sidebar:
    st.header("📂 Evidence Locker")
    uploaded_file = st.file_uploader("Upload Contract (PDF)", type="pdf")
    
    if uploaded_file:
        # Save temp file because Librarian needs a path
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(uploaded_file.read())
            tmp_path = tmp.name
        
        if st.button("🧠 Ingest into Brain"):
            with st.spinner("Reading & Indexing..."):
                try:
                    ingest_document(tmp_path)
                    st.success("Document Memorized!")
                    os.remove(tmp_path) # Cleanup
                except Exception as e:
                    st.error(f"Ingestion Failed: {e}")

    st.divider()
    mode = st.radio("Agent Mode", ["Chat with Docs (Q&A)", "Full Case Analysis (Graph)"])

# --- MAIN SCREEN ---

if mode == "Chat with Docs (Q&A)":
    st.header("💬 Interrogate the Evidence")
    
    # Chat History
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # User Input
    if query := st.chat_input("Ask about the contract (e.g., 'Is rain force majeure?')..."):
        # 1. User Message
        st.session_state.messages.append({"role": "user", "content": query})
        with st.chat_message("user"):
            st.markdown(query)

        # 2. AI Response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                # Call the Q&A Agent directly
                response = qa_agent({"user_query": query})
                answer = response["qa_history"][0]["answer"]
                st.markdown(answer)
                
        # 3. Save History
        st.session_state.messages.append({"role": "assistant", "content": answer})

else: # Full Graph Mode
    st.header("🕵️‍♂️ Multi-Agent Investigation")
    st.info("This runs the full Timeline -> Research -> Draft pipeline.")
    
    if st.button("🚀 Launch Investigation"):
        with st.spinner("Agents are working..."):
            # Run the full graph
            initial_state = {"user_query": "Breach of contract analysis"}
            final_state = brain_app.invoke(initial_state)
            
            # Display Draft
            if "drafts" in final_state and final_state["drafts"]:
                st.subheader("📜 Generated Legal Notice")
                st.markdown(final_state["drafts"][0]["content"])
            
            # Display Research
            if "research_findings" in final_state:
                st.subheader("📚 Case Law Research")
                st.json(final_state["research_findings"])