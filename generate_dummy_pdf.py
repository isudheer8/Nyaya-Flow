from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

def create_legal_pdf(filename):
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter

    # --- Header ---
    c.setFont("Helvetica-Bold", 16)
    c.drawString(72, height - 72, "SERVICE AGREEMENT")
    
    c.setFont("Helvetica", 10)
    c.drawString(72, height - 90, "Between: TechCorp Solutions (Client) AND LogisticsPro Inc. (Provider)")
    c.drawString(72, height - 104, "Date: January 1, 2024")
    
    # --- The Content (The "Facts" for the AI) ---
    text_object = c.beginText(72, height - 150)
    text_object.setFont("Helvetica", 11)
    
    lines = [
        "1. SCOPE OF SERVICES",
        "Provider agrees to deliver server racks to Client's Hyderabad facility.",
        "Delays exceeding 48 hours will incur a penalty of 5% per day.",
        "",
        "2. PAYMENT TERMS",
        "Client shall pay $50,000 USD upon successful delivery.",
        "Invoices must be submitted via the 'Nyaya-Portal' only.",
        "",
        "3. TERMINATION CLAUSE",
        "Either party may terminate this agreement with exactly 30 days' written notice.",
        "Immediate termination is permitted only if a party commits a 'Material Breach'.",
        "",
        "4. FORCE MAJEURE (The 'Trap' Clause)",
        "Neither party is liable for failure to perform due to 'Acts of God' (Earthquakes, Wars).",
        "CRITICAL EXCEPTION: Ordinary weather events, including heavy rain or monsoon floods,",
        "are explicitly EXCLUDED from Force Majeure. The Provider assumes all weather risks.",
        "Notice of any event must be provided within 24 hours.",
        "",
        "5. DISPUTE RESOLUTION",
        "All disputes shall be resolved via arbitration in Bangalore, India.",
        "The language of arbitration shall be English.",
        "",
        "Signed,",
        "CEO, TechCorp Solutions"
    ]
    
    for line in lines:
        text_object.textLine(line)
        
    c.drawText(text_object)
    c.save()
    print(f"✅ Generated Synthetic Contract: {filename}")

if __name__ == "__main__":
    create_legal_pdf("sample_contract.pdf")