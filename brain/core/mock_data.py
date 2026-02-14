# FIX: Absolute import
from brain.core.state import Email, LegalDoc

MOCK_EMAILS: list[Email] = [
    {
        "id": "e1",
        "sender": "client@techcorp.com",
        "subject": "Urgent: Shipment Delay",
        "body": "Hi, just letting you know the server shipment scheduled for June 10th might be late due to the floods.",
        "timestamp": "2024-06-08 10:00 AM"
    },
    {
        "id": "e2",
        "sender": "vendor@logistics.com",
        "subject": "Re: Shipment Delay",
        "body": "We received your notice. However, our contract states that 'weather events' must be declared within 24 hours. You emailed us 48 hours after the rain started.",
        "timestamp": "2024-06-12 09:00 AM"
    }
]

MOCK_DOCS: list[LegalDoc] = [
    {
        "title": "Service Agreement 2024",
        "content": "Clause 14 (Force Majeure): The chaotic events must be reported within 24 hours of occurrence via registered post or official email. Failure to do so waives the right to claim relief."
    }
]