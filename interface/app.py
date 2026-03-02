import streamlit as st
import os
import tempfile
import sys
import time
from pathlib import Path

# Connect UI to Brain
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import our backend tools, including the Supabase client directly
from brain.core.librarian import create_case, ingest_files, supabase
from brain.core.mail_fetcher import fetch_case_emails
from brain.agents.qa.qa import qa_agent
from brain.main import app as brain_app

st.set_page_config(page_title="Nyaya Flow", layout="wide", page_icon="⚖️")

st.title("⚖️ Nyaya Flow: Enterprise Edition")

# --- HELPER FUNCTIONS ---
def get_all_cases():
    """Fetches all past cases from the database."""
    try:
        response = supabase.table("cases").select("id", "title", "client_name").order("created_at", desc=True).execute()
        return response.data
    except Exception as e:
        st.sidebar.error(f"Database connection error: {e}")
        return []

# --- SESSION STATE ---
if "active_case_id" not in st.session_state:
    st.session_state.active_case_id = None
if "active_case_title" not in st.session_state:
    st.session_state.active_case_title = None
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- SIDEBAR: Case Management ---
with st.sidebar:
    st.header("📂 1. Case Hub")
    
    # Show Case Selection if no case is active
    if not st.session_state.active_case_id:
        tab1, tab2 = st.tabs(["📂 Open Existing", "🆕 Create New"])
        
        with tab1:
            cases = get_all_cases()
            if cases:
                case_options = {f"{c['title']} ({c.get('client_name', 'No Client')})": c['id'] for c in cases}
                selected_case = st.selectbox("Select a Case File", list(case_options.keys()))
                if st.button("🔓 Load Case File"):
                    st.session_state.active_case_id = case_options[selected_case]
                    st.session_state.active_case_title = selected_case
                    st.session_state.messages = []
                    st.rerun()
            else:
                st.info("No cases found. Create one first!")

        with tab2:
            case_title = st.text_input("Case Title (e.g., TechCorp vs Vendor)")
            client_name = st.text_input("Client Name")
            
            if st.button("🆕 Create Case"):
                if case_title:
                    with st.spinner("Initializing Database..."):
                        case_id = create_case(title=case_title, client_name=client_name)
                        st.session_state.active_case_id = case_id
                        st.session_state.active_case_title = case_title
                        st.rerun()
                else:
                    st.error("Case Title is required!")
    
    # If a case IS active, show the evidence uploader & tools
    if st.session_state.active_case_id:
        st.success(f"**Active Case:**\n{st.session_state.active_case_title}")
        
        if st.button("❌ Close Case"):
            st.session_state.active_case_id = None
            st.session_state.active_case_title = None
            st.session_state.messages = []
            st.rerun()

        st.divider()
        st.header("📄 2. Add Evidence")
        
        # --- UPLOAD PDFs ---
        with st.expander("Upload Local PDFs", expanded=False):
            uploaded_files = st.file_uploader("Upload Evidence", type="pdf", accept_multiple_files=True)
            if st.button("🧠 Ingest PDFs"):
                if uploaded_files:
                    with st.spinner(f"Running Vision OCR and indexing {len(uploaded_files)} files..."):
                        tmp_paths = []
                        for uf in uploaded_files:
                            with tempfile.NamedTemporaryFile(delete=False, suffix=f"_{uf.name}") as tmp:
                                tmp.write(uf.read())
                                tmp_paths.append(tmp.name)
                        
                        ingest_files(tmp_paths, st.session_state.active_case_id)
                        
                        for path in tmp_paths:
                            os.remove(path)
                        st.success("PDFs Indexed successfully!")
                else:
                    st.error("Upload at least one document.")
        
        # --- FETCH GMAIL ---
        with st.expander("Fetch Client Emails", expanded=False):
            gmail_query = st.text_input("Gmail Search Query", value="has:attachment filename:pdf")
            if st.button("📥 Sync Inbox"):
                with st.spinner("Searching inbox and extracting attachments..."):
                    fetch_case_emails(st.session_state.active_case_id, gmail_query)
                    st.success("Emails & attachments synced to case!")

    st.divider()
    mode = st.radio("Operating Mode", ["💬 Interrogate Evidence (Q&A)", "🕵️‍♂️ Multi-Agent Investigation"])

# --- MAIN SCREEN ---
if not st.session_state.active_case_id:
    st.info("👈 Please select or create a case from the sidebar to begin working.")
    
    # Empty state graphic/instructions could go here
    st.markdown("### Welcome to Nyaya Flow.")
    st.write("1. Create a case file to generate a unique secure database ID.")
    st.write("2. Upload scanned PDFs or sync your client's Gmail threads.")
    st.write("3. Let the LangGraph AI team build your timeline and draft your legal notices.")

else:
    if mode == "💬 Interrogate Evidence (Q&A)":
        st.header("💬 Direct Case Interrogation")
        st.caption("Chat directly with the uploaded evidence. Hallucinations are restricted.")

        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        if query := st.chat_input("e.g., 'What dates were mentioned in the client emails?'"):
            st.session_state.messages.append({"role": "user", "content": query})
            with st.chat_message("user"):
                st.markdown(query)

            with st.chat_message("assistant"):
                with st.spinner("Searching vector database..."):
                    response = qa_agent({"user_query": query, "case_id": st.session_state.active_case_id})
                    answer = response.get("qa_history", [{"answer": "No answer found."}])[0]["answer"]
                    st.markdown(answer)
                    
            st.session_state.messages.append({"role": "assistant", "content": answer})

    else: 
        st.header("🕵️‍♂️ Multi-Agent Investigation Team")
        st.info("Deploy the autonomous AI legal team to process the evidence and draft documents.")
        
        drafting_goal = st.text_area(
            "Investigation Objective:", 
            value="Draft a formal legal notice demanding immediate action, citing relevant precedents.",
            help="Tell the Drafting Agent exactly what you want it to write."
        )
        
        # 🚀 NEW: The BNS/IPC Toggle
        include_statutes = st.checkbox("⚖️ Automatically map case facts to specific BNS / IPC statutes", value=True)
        
        if st.button("🚀 Launch Investigation", type="primary"):
            
            if include_statutes:
                final_query = drafting_goal + " CRITICAL INSTRUCTION: You must explicitly identify and cite the relevant sections of the Bharatiya Nyaya Sanhita (BNS) or Indian Penal Code (IPC) that apply to these case facts."
            else:
                final_query = drafting_goal
                
            # 🚀 NEW: The Patience Animation (UX trick)
            with st.status("Initializing Legal Agents...", expanded=True) as status:
                st.write("⏳ Waking up the Timeline Agent...")
                time.sleep(1) # Tiny pause for UI effect
                st.write("📚 Reading evidence from the Supabase Vector Vault...")
                
                initial_state = {
                    "user_query": final_query,
                    "case_id": st.session_state.active_case_id
                }
                
                try:
                    # The actual heavy lifting happens here
                    final_state = brain_app.invoke(initial_state)
                    
                    st.write("⚖️ Researcher Agent querying case law...")
                    st.write("📝 Senior Drafter formatting the final document...")
                    status.update(label="Investigation Complete! ✅", state="complete", expanded=False)
                    
                    if "drafts" in final_state and final_state["drafts"]:
                        draft_content = final_state["drafts"][0]["content"]
                        st.subheader("📜 Generated Legal Document")
                        st.markdown(draft_content)
                        
                        # 🚀 NEW: Download Button
                        st.download_button(
                            label="⬇️ Download as Text File",
                            data=draft_content,
                            file_name=f"{st.session_state.active_case_title.replace(' ', '_')}_Notice.md",
                            mime="text/markdown"
                        )
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        if "timeline" in final_state and final_state["timeline"]:
                            with st.expander("Show Extracted Timeline"):
                                st.json(final_state["timeline"])
                    with col2:        
                        if "research_findings" in final_state and final_state["research_findings"]:
                            with st.expander("Show Legal Research (DuckDuckGo)"):
                                st.json(final_state["research_findings"])
                                
                except Exception as e:
                    status.update(label="Investigation Failed ❌", state="error", expanded=True)
                    st.error(f"Error during graph execution: {e}")