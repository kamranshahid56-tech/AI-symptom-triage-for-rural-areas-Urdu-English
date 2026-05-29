#Redis conversation memory
# session.py
import redis
import json
import os
from dotenv import load_dotenv

load_dotenv()

# Connect to local Redis
r = redis.Redis.from_url(
    os.environ["REDIS_URL"],
    decode_responses=True
)

TTL = int(os.environ.get("SESSION_TTL_SECONDS", 86400))  # 24 hours
MAX_HISTORY = 10  # keep last 10 messages — avoids huge context


def get_history(phone: str) -> list:
    """
    Load conversation history for a phone number.
    Returns list of {"role": "user"/"assistant", "content": "..."}
    """
    raw = r.get(f"session:{phone}")
    if not raw:
        return []
    return json.loads(raw)


def save_history(phone: str, history: list):
    """
    Save updated conversation history.
    Trims to MAX_HISTORY to keep context window manageable.
    Resets 24h TTL on every save.
    """
    # Keep only the last MAX_HISTORY messages
    trimmed = history[-MAX_HISTORY:]
    r.setex(
        f"session:{phone}",
        TTL,
        json.dumps(trimmed, ensure_ascii=False)
    )


def add_exchange(phone: str, user_msg: str, bot_reply: str):
    """
    Add one user + assistant exchange to history.
    This is the only function main.py needs to call.
    """
    history = get_history(phone)
    history.append({"role": "user",      "content": user_msg})
    history.append({"role": "assistant", "content": bot_reply})
    save_history(phone, history)


def clear_session(phone: str):
    """Reset conversation — useful for testing."""
    r.delete(f"session:{phone}")
    print(f"✓ Session cleared for {phone}")


def is_message_processed(msg_id: str) -> bool:
    """
    Check if a message has already been processed.
    Uses WhatsApp message ID for idempotency.
    """
    return r.exists(f"msg_processed:{msg_id}") > 0


def mark_message_processed(msg_id: str, ttl: int = 3600):
    """
    Mark a message as processed to prevent duplicate handling.
    Stores for 1 hour (3600 seconds) by default — enough to catch retries
    but doesn't waste storage long-term.
    """
    r.setex(f"msg_processed:{msg_id}", ttl, "1")


# Test Redis connection on import
try:
    r.ping()
    print("✓ Redis connected")
except Exception as e:
    print(f"✗ Redis connection failed: {e}")