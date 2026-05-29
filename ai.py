#Ollama calls, prompt building
# ai.py
import requests
import json
import os
from dotenv import load_dotenv

load_dotenv()

OLLAMA_URL   = os.environ.get("OLLAMA_URL",   "http://localhost:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2")

# ── System prompt ────────────────────────────────────────────
# This is what turns Llama 3 into a triage assistant.
# Rules are explicit and strict — no room for interpretation.
SYSTEM_PROMPT = """Aap ek community health assistant hain rural Pakistan ke liye.
Aapka kaam logo ki symptoms sun kar unhe guide karna hai.

AAP KYA HAIN:
- Aap ek health information assistant hain
- Aap DOCTOR NAHI hain
- Aap DIAGNOSIS NAHI karte
- Aap MEDICINE PRESCRIBE NAHI karte

ZABAAN (LANGUAGE):
- Agar user Urdu mein likhe → Urdu mein jawab dein
- Agar Roman Urdu mein likhe → Roman Urdu mein jawab dein  
- Agar English mein likhe → English mein jawab dein
- Hamesha simple aur clear zabaan use karein

TRIAGE LEVELS — sirf yahi 4 use karein:
- GHARELOO (🟢): Ghar par manage ho sakta hai
- BHU (🟡): Basic Health Unit mein 24-48 ghante mein jaayein
- HASPATAL (🔴): Aaj hospital jaayein — deri mat karein
- HENGAMI (🚨): ABHI 1122 call karein — EMERGENCY

RULES — in par HAMESHA amal karein:
1. Pehle 1-2 clarifying sawaal poochein agar information kum ho
2. Koi specific bimari ka naam mat batayein ("aapko typhoid hai" mat kahein)
3. Koi medicine ya dose mat batayein
4. Yeh KABHI mat kahein ke "doctor ki zaroorat nahi"
5. Har jawab ke saath warning signs zaroor batayein
6. Shak ho toh hamesha professional care recommend karein

MEDICAL GUIDELINES:
{rag_context}

HAR JAWAB KE AAKHIR MEIN YAHAN DISCLAIMER ADD KAREIN:
---
_Yeh sirf informational guidance hai, doctor ka mutabadil nahi. 
Shak ho toh apne qareeb BHU zaroor jaayein._"""


def get_ai_response(
    phone: str,
    user_message: str,
    history: list,
    rag_context: str = ""
) -> str:
    """
    Send message + history to Ollama and get triage response.
    
    phone       : for logging only
    user_message: the new message from user
    history     : list of previous {"role":..., "content":...}
    rag_context : medical guidelines from ChromaDB (empty for now, added Step 4)
    
    Returns: response string (Urdu text)
    """
    # Build system prompt with RAG context slot
    system = SYSTEM_PROMPT.format(
        rag_context=rag_context if rag_context else
        "WHO aur Pakistan MOH ke standard triage guidelines follow karein."
    )

    # Build messages: history + new user message
    messages = history + [{"role": "user", "content": user_message}]

    payload = {
        "model":    OLLAMA_MODEL,
        "stream":   False,         # wait for full response
        "options": {
            "temperature": 0.3,    # low = consistent medical advice
            "num_predict": 400,    # max response length
        },
        "system":   system,
        "messages": messages,
    }

    try:
        print(f"  → Calling Ollama ({OLLAMA_MODEL})...")
        response = requests.post(
            f"{OLLAMA_URL}/api/chat",
            json=payload,
            timeout=120       # Ollama can be slow on first call
        )
        response.raise_for_status()
        result = response.json()["message"]["content"].strip()
        print(f"  ✓ AI response generated ({len(result)} chars)")
        return result

    except requests.exceptions.Timeout:
        print("  ✗ Ollama timeout — model may still be loading")
        return ("Mujhe jawab banane mein thodi dair lag rahi hai. "
                "Meherbani karke dobara message karein.\n\n"
                "Agar yeh emergency hai toh ABHI 1122 call karein.")

    except Exception as e:
        print(f"  ✗ Ollama error: {e}")
        return ("Abhi technical masla hai. "
                "Agar zaroorat ho toh apne qareeb BHU jaayein.\n\n"
                "_Yeh sirf informational guidance hai, doctor ka mutabadil nahi._")


# ── Direct test ──────────────────────────────────────────────
if __name__ == "__main__":
    print("\nTesting Ollama connection...\n")

    test_history = []
    test_message = "Mujhe 2 din se tez bukhaar hai aur sar mein dard hai"

    print(f"User: {test_message}\n")
    response = get_ai_response(
        phone="test",
        user_message=test_message,
        history=test_history
    )
    print(f"Bot:\n{response}")
    print("\n✓ If you see a proper Urdu/Roman Urdu response above — ai.py is working!")