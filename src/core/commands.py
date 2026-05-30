# Command handling - reset, help
from src.persistence.session import clear_session
from src.utils.logger import get_today_stats

# Keywords that trigger special commands
RESET_KEYWORDS = [
    "reset", "naya", "dobara", "start", "shuru",
    "clear", "naye sir se", "restart"
]

HELP_KEYWORDS = [
    "help", "madad", "guide", "kaise", "instructions",
    "kya kar sakta", "kya ho sakta"
]

RESET_REPLY = """✅ *Naya conversation shuru hua!*

Aap mujhe apni symptoms bata sakte hain:

Misaal ke taur par:
• "Mujhe 2 din se bukhaar hai"
• "Bachche ko dast ho rahe hain"
• "Seene mein dard hai"

Ya voice note bhi bhej sakte hain 🎙️

---
_Yeh sirf informational guidance hai, doctor ka mutabadil nahi._"""

HELP_REPLY = """🏥 *Triage Bot — Madad*

Main aapki symptoms sun kar guide kar sakta hoon:

✅ *Main kya kar sakta hoon:*
• Symptoms sun kar severity assess karna
• Ghar par kya karein — batana
• BHU ya hospital kab jaana — guide karna
• Voice notes samajhna 🎙️

❌ *Main kya NAHI kar sakta:*
• Bimari diagnose karna
• Dawai suggest karna
• Doctor ka mutabadil banana

📞 *Emergency numbers:*
• Rescue: *1122*
• Ambulance: *115*

_Naya conversation shuru karne ke liye "reset" likhein._"""


def check_command(phone: str, message: str) -> str | None:
    """
    Check if message is a special command.
    Returns reply string if command found, None if regular message.
    """
    text = message.lower().strip()

    # Reset command
    if any(kw in text for kw in RESET_KEYWORDS):
        clear_session(phone)
        print(f"  🔄 Session reset for {phone}")
        return RESET_REPLY

    # Help command
    if any(kw in text for kw in HELP_KEYWORDS):
        return HELP_REPLY

    return None   # not a command — proceed to AI
