#Emergency detection, guardrails
# safety.py

# Emergency keywords in Urdu, Roman Urdu, and English
# Covers voice transcription variations and common typos
EMERGENCY_KEYWORDS = [
    # Urdu script
    "سانس نہیں", "بے ہوش", "دل کا دورہ", "بہت زیادہ خون",
    "دورہ پڑا", "سینے میں درد", "زہر کھایا",
    # Roman Urdu (how most people actually type)
    "saans nahi", "sans nahi", "be hosh", "behosh",
    "dil ka dora", "khoon bahut", "bohat khoon",
    "dora para", "seene mein dard", "chat par gir",
    "zehar", "neend nahi aa",
    # English
    "cant breathe", "can't breathe", "not breathing",
    "unconscious", "heart attack", "heavy bleeding",
    "seizure", "convulsion", "overdose", "poisoning",
    "chest pain", "chest tightness",
]

EMERGENCY_REPLY = """🚨 *YEH HENGAMI SOORAT-E-HAAL HAI*

Fori taur par yeh karein:

🔴 *Rescue:* 1122
🔴 *Ambulance:* 115  
🔴 *Edhi Foundation:* 115
🔴 *Nearest hospital emergency*

_Khud drive mat karein — kisi ko bulaein ya ambulance mangwaein._

---
🚨 *THIS IS AN EMERGENCY*
Call 1122 (Rescue) or 115 (Ambulance) immediately."""


def is_emergency(text: str) -> bool:
    """
    Check if message contains emergency keywords.
    Case-insensitive, handles common variations.
    Returns True if ANY keyword found.
    """
    t = text.lower().strip()
    return any(keyword.lower() in t for keyword in EMERGENCY_KEYWORDS)


def get_emergency_reply() -> str:
    return EMERGENCY_REPLY


# Quick test
if __name__ == "__main__":
    tests = [
        ("saans nahi aa raha", True),
        ("mujhe bukhaar hai", False),
        ("behosh ho gaya", True),
        ("pet mein dard hai", False),
        ("chest pain ho raha hai", True),
    ]
    print("\nTesting emergency detection:")
    for text, expected in tests:
        result = is_emergency(text)
        status = "✓" if result == expected else "✗"
        print(f"  {status} '{text}' → {result} (expected {expected})")