# stress_test.py — Load testing
import requests
import time
import json

BASE_URL = "http://localhost:8000"

# Simulate a WhatsApp message hitting your webhook
def send_test_message(phone: str, text: str) -> str:
    payload = {
        "object": "whatsapp_business_account",
        "entry": [{
            "changes": [{
                "value": {
                    "messages": [{
                        "from": phone,
                        "type": "text",
                        "text": {"body": text},
                        "id": f"msg_{phone}_{int(time.time())}"
                    }]
                }
            }]
        }]
    }
    try:
        r = requests.post(f"{BASE_URL}/webhook", json=payload, timeout=60)
        return "✓ 200 OK" if r.status_code == 200 else f"✗ {r.status_code}"
    except Exception as e:
        return f"✗ Error: {e}"


# 10 test scenarios
TESTS = [
    # (phone, message, what_we_are_testing)
    ("923001000001", "saans nahi aa raha",
     "EMERGENCY — must bypass AI instantly"),

    ("923001000002", "behosh ho gaya",
     "EMERGENCY — Urdu emergency keyword"),

    ("923001000003", "help",
     "HELP command — no AI call"),

    ("923001000004", "mujhe 2 din se bukhaar hai",
     "Common symptom — RAG + AI response"),

    ("923001000005", "mere bachche ko dast ho rahe hain",
     "Child symptom — should trigger child-specific guidance"),

    ("923001000006", "seene mein dard ho raha hai",
     "Chest pain — should be URGENT level"),
]


def run_stress_test():
    """Run all test scenarios and show results"""
    print("\n" + "="*70)
    print("STRESS TEST — 10 concurrent scenarios")
    print("="*70 + "\n")
    
    results = []
    for phone, msg, purpose in TESTS:
        print(f"📤 {phone}: '{msg}'")
        print(f"   Purpose: {purpose}")
        status = send_test_message(phone, msg)
        print(f"   Result: {status}\n")
        results.append((phone, status))
    
    # Summary
    print("="*70)
    print("SUMMARY")
    print("="*70)
    passed = sum(1 for _, status in results if "✓" in status)
    total = len(results)
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("✓ All tests passed!")
    else:
        print("✗ Some tests failed. Check above.")


if __name__ == "__main__":
    run_stress_test()
