# Logging utilities
import os
import json
from datetime import datetime
from pathlib import Path

LOG_DIR = Path("./logs")
LOG_DIR.mkdir(exist_ok=True)   # create logs/ folder if not exists


def log_conversation(phone: str, message: str,
                     reply: str, msg_type: str = "text"):
    """
    Append one exchange to today's log file.
    File: logs/YYYY-MM-DD.jsonl
    Format: one JSON object per line (easy to parse later)
    Phone number is hashed for privacy.
    """
    # Hash phone number — store anonymized ID not real number
    import hashlib
    phone_hash = hashlib.sha256(phone.encode()).hexdigest()[:12]

    entry = {
        "timestamp":  datetime.now().isoformat(),
        "phone_hash": phone_hash,
        "type":       msg_type,        # text / audio
        "user":       message[:500],   # cap at 500 chars
        "bot":        reply[:1000],    # cap at 1000 chars
        "emergency":  "1122" in reply or "HENGAMI" in reply
    }

    today = datetime.now().strftime("%Y-%m-%d")
    log_file = LOG_DIR / f"{today}.jsonl"

    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def log_error(phone: str, error: str):
    """Log errors separately for debugging."""
    import hashlib
    phone_hash = hashlib.sha256(phone.encode()).hexdigest()[:12]

    entry = {
        "timestamp":  datetime.now().isoformat(),
        "phone_hash": phone_hash,
        "ERROR":      str(error)
    }

    today = datetime.now().strftime("%Y-%m-%d")
    log_file = LOG_DIR / f"{today}-errors.jsonl"

    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def get_today_stats():
    """
    Count conversations from today.
    Returns dict: {"total": X, "emergencies": Y}
    """
    today = datetime.now().strftime("%Y-%m-%d")
    log_file = LOG_DIR / f"{today}.jsonl"

    stats = {"total": 0, "emergencies": 0}

    if not log_file.exists():
        return stats

    with open(log_file, "r", encoding="utf-8") as f:
        for line in f:
            try:
                entry = json.loads(line)
                stats["total"] += 1
                if entry.get("emergency"):
                    stats["emergencies"] += 1
            except:
                pass

    return stats
