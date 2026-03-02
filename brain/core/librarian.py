import os
import fitz  # PyMuPDF
import base64
import time
from pathlib import Path
from dotenv import load_dotenv
from supabase.client import create_client
from langchain_text_splitters import RecursiveCharacterTextSplitter
from fastembed import TextEmbedding
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage

# --- 1. SETUP ---
root_dir = Path(__file__).resolve().parent.parent.parent
env_path = root_dir / ".env"
load_dotenv(dotenv_path=env_path)

supabase_url = os.getenv("SUPABASE_URL")
supabase_key = os.getenv("SUPABASE_KEY")
if not supabase_url or not supabase_key:
    raise ValueError(f"❌ Could not find Supabase keys! Looked in: {env_path}")

supabase = create_client(supabase_url, supabase_key)
embedding_model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)

# 🚀 FIX 1: Upgrade to Groq's active Vision model
vision_llm = ChatGroq(model="meta-llama/llama-4-scout-17b-16e-instruct")

# --- 2. CORE LOGIC ---
def create_case(title: str, client_name: str = "") -> str:
    data = {"title": title, "client_name": client_name}
    response = supabase.table("cases").insert(data).execute()
    return response.data[0]["id"]

def ingest_files(file_paths: list, case_id: str):
    """Processes PDFs using a Hybrid PyMuPDF + Vision OCR approach."""
    for file_path in file_paths:
        filename = os.path.basename(file_path)
        print(f"📄 Processing: {filename}")
        
        try:
            doc = fitz.open(file_path)
            full_text = ""
            
            # 1. Smart Page-by-Page Extraction
            for page_num, page in enumerate(doc):
                text = page.get_text().strip()
                # Check if the page contains any photos, stamps, or image layers
                has_images = len(page.get_images()) > 0 
                
                # Keep whatever digital text PyMuPDF found
                if len(text) > 0:
                    full_text += text + "\n"
                
                # 🚀 FIX 2: The Hybrid OCR Trigger
                # Trigger if it's mostly blank OR if it contains an image (like an ID card)
                if len(text) < 150 or has_images:
                    print(f"   👀 Page {page_num + 1} looks like a scan. Triggering Vision OCR...")
                    
                    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
                    img_base64 = base64.b64encode(pix.tobytes("png")).decode("utf-8")
                    
                    message = HumanMessage(
                        content=[
                            {"type": "text", "text": "Extract all text and data from this document exactly as written. Preserve table formats, ID numbers, and key-value pairs. Do not add conversational text."},
                            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{img_base64}"}}
                        ]
                    )
                    
                    try:
                        vision_res = vision_llm.invoke([message])
                        # Append the Vision OCR data to the digital text
                        full_text += "\n--- OCR EXTRACTION ---\n" + vision_res.content + "\n"

                        time.sleep(2)

                    except Exception as e:
                        print(f"   ⚠️ Vision OCR failed on page {page_num + 1}: {e}")
            
            if not full_text.strip():
                print(f"❌ No text could be extracted from {filename} at all.")
                continue

            # 2. Register Document in DB
            doc_data = {
                "case_id": case_id,
                "filename": filename,
                "extracted_text": full_text,
                "file_type": "pdf"
            }
            doc_res = supabase.table("documents").insert(doc_data).execute()
            doc_id = doc_res.data[0]["id"]
            
            # 3. Chunk Text
            chunks = text_splitter.split_text(full_text)
            
            # 4. Embed & Upload Chunks
            for i, chunk in enumerate(chunks):
                vector = list(embedding_model.embed(chunk))[0].tolist()
                chunk_data = {
                    "document_id": doc_id,
                    "chunk_index": i,
                    "chunk_text": chunk,
                    "embedding": vector
                }
                supabase.table("document_chunks").insert(chunk_data).execute()
                
            # 5. Update Metadata
            supabase.table("documents").update({"chunk_count": len(chunks)}).eq("id", doc_id).execute()
            print(f"✅ Indexed {len(chunks)} chunks for {filename}\n")
            
        except Exception as e:
            print(f"❌ Failed to process {filename}: {e}")