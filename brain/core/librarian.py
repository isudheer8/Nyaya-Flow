import os
from dotenv import load_dotenv
# Load secrets BEFORE importing Supabase
load_dotenv()

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings.fastembed import FastEmbedEmbeddings
from langchain_community.vectorstores import SupabaseVectorStore
from supabase.client import Client, create_client

# 1. Connect to Supabase
supabase_url = os.getenv("SUPABASE_URL")
supabase_key = os.getenv("SUPABASE_KEY")
supabase = create_client(supabase_url, supabase_key)

embeddings = FastEmbedEmbeddings(model_name="BAAI/bge-small-en-v1.5")

def ingest_document(file_path: str):
    print(f"📖 Reading {file_path}...")
    loader = PyPDFLoader(file_path)
    docs = loader.load()
    
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_documents(docs)
    
    print(f"🧩 Split into {len(chunks)} chunks. Uploading to Supabase...")
    
    SupabaseVectorStore.from_documents(
        documents=chunks,
        embedding=embeddings,
        client=supabase,
        table_name="documents",
        query_name="match_documents"
    )
    print("✅ Success! The Brain now remembers this document.")

if __name__ == "__main__":
    # Ingest our generated file
    ingest_document("sample_contract.pdf")