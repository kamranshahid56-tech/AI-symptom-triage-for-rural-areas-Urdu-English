#Send messages via Meta API
# whatsapp.py
import requests
import os
from dotenv import load_dotenv

load_dotenv()

PHONE_ID  = os.environ["WA_PHONE_NUMBER_ID"]
TOKEN     = os.environ["WA_ACCESS_TOKEN"]
API_URL   = f"https://graph.facebook.com/v19.0/{PHONE_ID}/messages"

def send_text(to: str, message: str) -> bool:
    """
    Send a plain text WhatsApp message.
    'to' is the phone number e.g. '923001234567' (no + sign)
    Returns True if sent successfully, False otherwise.
    """
    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": to,
        "type": "text",
        "text": {"body": message}
    }

    try:
        response = requests.post(API_URL, json=payload, headers=headers, timeout=10)
        if response.status_code == 200:
            print(f"✓ Message sent to {to}")
            return True
        else:
            print(f"✗ Failed to send: {response.status_code} — {response.text}")
            return False
    except Exception as e:
        print(f"✗ Error sending message: {e}")
        return False


def extract_phone(wa_from: str) -> str:
    """
    Meta sends phone as '923001234567' — already clean.
    This helper future-proofs if format changes.
    """
    return wa_from.replace("+", "").strip()


# Quick test — run this file directly to verify sending works
if __name__ == "__main__":
    import sys
    test_number = input("Enter your WhatsApp number (e.g. 923001234567): ")
    success = send_text(test_number, "✅ triage-bot is connected and working!")
    if success:
        print("Check your WhatsApp — you should have received a message.")
    else:
        print("Something went wrong — check your .env values.")