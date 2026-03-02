import os
import base64
import tempfile
from pathlib import Path
from dotenv import load_dotenv
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from supabase.client import create_client

# Import our powerful Librarian
from brain.core.librarian import ingest_files

# --- 1. SETUP ---
root_dir = Path(__file__).resolve().parent.parent.parent
env_path = root_dir / ".env"
load_dotenv(dotenv_path=env_path)

supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

# If modifying these scopes, delete the file token.json.
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

def get_gmail_service():
    """Authenticates the user and returns the Gmail service object."""
    creds = None
    token_path = root_dir / 'token.json'
    creds_path = root_dir / 'credentials.json'

    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(creds_path), SCOPES)
            creds = flow.run_local_server(port=0)
        
        with open(token_path, 'w') as token:
            token.write(creds.to_json())

    return build('gmail', 'v1', credentials=creds)

def fetch_case_emails(case_id: str, search_query: str):
    """Searches Gmail, saves email text to DB, and processes PDF attachments."""
    service = get_gmail_service()
    print(f"🔍 Searching Gmail for: '{search_query}'...")
    
    results = service.users().messages().list(userId='me', q=search_query).execute()
    messages = results.get('messages', [])

    if not messages:
        print("📭 No messages found.")
        return

    for msg in messages:
        msg_id = msg['id']
        message = service.users().messages().get(userId='me', id=msg_id, format='full').execute()
        
        payload = message.get('payload', {})
        headers = payload.get('headers', [])
        
        # Extract basic metadata
        subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
        sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')
        date_sent = next((h['value'] for h in headers if h['name'] == 'Date'), None)
        thread_id = message.get('threadId')
        
        print(f"\n📨 Found Email: {subject} (from {sender})")

        # Extract Body and Attachments
        body_text = ""
        attachments = []
        
        parts = [payload]
        if 'parts' in payload:
            parts.extend(payload['parts'])
            
        for part in parts:
            mime_type = part.get('mimeType')
            body_data = part.get('body', {}).get('data')
            attachment_id = part.get('body', {}).get('attachmentId')
            
            # Get text
            if mime_type == 'text/plain' and body_data:
                body_text += base64.urlsafe_b64decode(body_data).decode('utf-8')
                
            # Get PDF Attachments
            if attachment_id and part.get('filename', '').lower().endswith('.pdf'):
                att = service.users().messages().attachments().get(
                    userId='me', messageId=msg_id, id=attachment_id).execute()
                file_data = base64.urlsafe_b64decode(att['data'])
                attachments.append({"filename": part['filename'], "data": file_data})

        # 1. Save Email to Supabase
        email_data = {
            "case_id": case_id,
            "gmail_message_id": msg_id,
            "gmail_thread_id": thread_id,
            "subject": subject,
            "sender": sender,
            "body_text": body_text,
            "has_attachments": len(attachments) > 0
        }
        
        try:
            supabase.table("emails").insert(email_data).execute()
            print("✅ Email saved to database.")
        except Exception as e:
            print(f"⚠️ Could not save email (might be duplicate): {e}")

        # 2. Process Attachments via Librarian
        if attachments:
            print(f"📎 Found {len(attachments)} PDF attachment(s). Sending to Librarian...")
            temp_paths = []
            for att in attachments:
                # Save attachment to temporary file
                temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
                temp_file.write(att['data'])
                temp_file.close()
                temp_paths.append(temp_file.name)
            
            # Trigger our OCR/Embed pipeline
            ingest_files(temp_paths, case_id)
            
            # Clean up temp files
            for path in temp_paths:
                os.remove(path)

# --- QUICK TEST BLOCK ---
if __name__ == "__main__":
    # Create a dummy case to test the upload
    from brain.core.librarian import create_case
    test_case_id = create_case("Gmail Integration Test", "Internal")
    
    # Change this to something you know is in your inbox with a PDF!
    test_query = "has:attachment filename:pdf" 
    
    fetch_case_emails(test_case_id, test_query)