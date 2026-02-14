# ⚖️ Nyaya-Flow: AI Legal Associate

**Nyaya-Flow** is an Agentic RAG (Retrieval-Augmented Generation) system designed to assist legal professionals. It acts as a "Legal Associate" that can read contracts, conduct case research, and answer complex legal queries with citation-backed accuracy.



## 🚀 Key Features

* **📄 Document Ingestion:** Upload PDF contracts; the "Librarian" agent indexes them into a Supabase Vector Store using `pgvector`.
* **🧠 Visual Memory (RAG):** Ask precise questions like *"Does rain count as Force Majeure?"* and get answers cited from specific clauses.
* **🕵️‍♂️ Multi-Agent Graph:** A LangGraph workflow that orchestrates specialized agents:
    * **Timeline Agent:** Extracts chronologies from case files.
    * **Research Agent:** Searches live case law via DuckDuckGo.
    * **Drafting Agent:** Compiles findings into professional legal notices.
* **⚡ High-Speed Inference:** Powered by **Groq LPU** running **Llama 3.3**.

---

## 🛠️ Tech Stack

* **Brain:** Python 3.10+, LangGraph, LangChain
* **Memory:** Supabase (PostgreSQL + pgvector)
* **Intelligence:** Llama 3.3-70b (via Groq API)
* **Interface:** Streamlit
* **Search:** DuckDuckGo Search API
* **Embeddings:** FastEmbed (Local, privacy-focused)

---

## ⚡ Quick Start Guide

Follow these steps to set up the project locally.

### 1. Clone the Repository
```bash
git clone [https://github.com/YOUR_USERNAME/nyaya-graph.git](https://github.com/YOUR_USERNAME/nyaya-graph.git)
cd nyaya-graph
```

### 2. Set up Virtual Environment
It is recommended to use uv or standard venv to keep dependencies clean.
```Bash
# Using uv (recommended)
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```


# Install Dependencies
```Bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Create a .env file in the root directory and add your API keys.

Code snippet
### --- 🧠 BRAIN (LLM Engine) ---

Get this from: [https://console.groq.com/keys](https://console.groq.com/keys)

GROQ_API_KEY="gsk_..."

### --- 🗄️ MEMORY (Database) ---
Get these from: Supabase Dashboard -> Project Settings -> API

SUPABASE_URL="[https://your-project-id.supabase.co](https://your-project-id.supabase.co)"

SUPABASE_KEY="eyJhbG..." # MUST be the 'service_role' (secret) key

### 4. Database Setup (Supabase)
Run the following SQL in your Supabase SQL Editor to enable Vector Search:

```SQL
-- Enable Vector Extension
create extension if not exists vector;

-- Create Documents Table
create table documents (
  id uuid primary key default gen_random_uuid(),
  content text,
  metadata jsonb,
  embedding vector(384) -- Matches FastEmbed model
);

-- Create Search Function
create or replace function match_documents (
  query_embedding vector(384),
  match_threshold float,
  match_count int
)
returns table (
  id uuid,
  content text,
  metadata jsonb,
  similarity float
)
language plpgsql stable
as $$
begin
  return query
  select
    documents.id,
    documents.content,
    documents.metadata,
    1 - (documents.embedding <=> query_embedding) as similarity
  from documents
  where 1 - (documents.embedding <=> query_embedding) > match_threshold
  order by documents.embedding <=> query_embedding
  limit match_count;
end;
$$;
```

## 🏃‍♂️ How to Run
### Option A: The Dashboard (Streamlit)
Launch the full UI to upload PDFs and chat with the AI.

```Bash
streamlit run interface/app.py
```

### Option B: The "Librarian" (CLI Ingestion)
To manually ingest a PDF without the UI:

```Bash
python -m brain.core.librarian
```

### 📂 Project Structure
```Plaintext
nyaya_flow/
├── brain/
│   ├── agents/          # The Workers (Researcher, Drafter, QA)
│   ├── core/            # State definitions & Librarian logic
│   └── main.py          # The LangGraph Orchestrator
├── interface/           # Streamlit Frontend Code
├── requirements.txt     # Python Dependencies
├── .env                 # Secrets (Not committed)
└── README.md            # Documentation
```