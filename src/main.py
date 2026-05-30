# main.py — FastAPI application setup and webhook routes
from fastapi import FastAPI, Request, Query
from dotenv import load_dotenv
from src.integrations import send_text, extract_phone, process_voice_note
from src.persistence import get_history, add_exchange, is_message_processed, mark_message_processed
from src.core import is_emergency, get_emergency_reply, check_command, search, build_knowledge_base, get_ai_response
from src.utils import log_conversation, log_error, get_today_stats
import os

load_dotenv()

app = FastAPI()
VERIFY_TOKEN = os.environ["WA_VERIFY_TOKEN"]


# ── Startup ────────────────────────────────────────────────
@app.on_event("startup")
async def startup():
    print("\n" + "="*50)
    print("  TRIAGE BOT — STARTING UP")
    print("="*50)
    build_knowledge_base()
    stats = get_today_stats()
    print(f"  Today's stats: {stats}")
    print("="*50 + "\n")


# ── Webhook verification ───────────────────────────────────
@app.get("/webhook")
async def verify_webhook(
    hub_mode:         str = Query(alias="hub.mode",         default=""),
    hub_challenge:    str = Query(alias="hub.challenge",    default=""),
    hub_verify_token: str = Query(alias="hub.verify_token", default="")
):
    if hub_mode == "subscribe" and hub_verify_token == VERIFY_TOKEN:
        print("✓ Webhook verified")
        return int(hub_challenge)
    return {"error": "verification failed"}


# ── Receive messages ───────────────────────────────────────
@app.post("/webhook")
async def receive_message(request: Request):
    data = await request.json()
    phone = "unknown"  # default in case of parse error

    try:
        entry = data["entry"][0]["changes"][0]["value"]
        if "messages" not in entry:
            return {"status": "ok"}

        msg    = entry["messages"][0]
        msg_id = msg.get("id", "unknown")
        phone  = extract_phone(msg["from"])
        mtype  = msg["type"]

        print(f"\n{'─'*40}")
        print(f"📩 From: {phone} | Type: {mtype} | ID: {msg_id}")

        # ── DEDUPLICATION: Skip if already processed ────────────
        if is_message_processed(msg_id):
            print(f"⚠️  DUPLICATE MESSAGE — skipping")
            return {"status": "ok"}
        
        # Mark immediately to prevent race conditions
        mark_message_processed(msg_id)

        # ── Text message ───────────────────────────────────
        if mtype == "text":
            body = msg["text"]["body"]
            print(f"   Text: {body}")
            reply = await handle_message(phone, body)
            if reply and send_text(phone, reply):
                log_conversation(phone, body, reply, "text")
            elif reply:
                log_error(phone, f"Failed to send reply: {reply[:100]}")

        # ── Voice note ─────────────────────────────────────
        elif mtype == "audio":
            audio_id = msg["audio"]["id"]
            print(f"   Audio ID: {audio_id}")

            if not send_text(phone, "🎙️ Aapka voice note mil gaya — thoda intezaar karein..."):
                log_error(phone, "Failed to send voice processing message")

            transcribed = process_voice_note(audio_id)

            if transcribed:
                print(f"   Transcribed: '{transcribed}'")
                reply = await handle_message(phone, transcribed)
                if reply:
                    reply = (f"🎙️ *Aapne kaha:* _{transcribed}_\n\n{reply}")
                    if send_text(phone, reply):
                        log_conversation(phone, transcribed, reply, "audio")
                    else:
                        log_error(phone, f"Failed to send audio reply: {reply[:100]}")
            else:
                reply = ("Maafi — voice note samajh nahi aaya.\n"
                         "Dobara bolein ya text mein likhein.")
                if send_text(phone, reply):
                    log_error(phone, "Whisper transcription failed")
                else:
                    log_error(phone, "Whisper transcription failed + failed to send error reply")

        # ── Image ──────────────────────────────────────────
        elif mtype == "image":
            reply = image_guidance()
            if send_text(phone, reply):
                log_conversation(phone, "[image]", reply, "image")
            else:
                log_error(phone, f"Failed to send image guidance")

        # ── Anything else ──────────────────────────────────
        else:
            reply = "Sirf text ya voice message bhejein. Shukriya."
            send_text(phone, reply)

    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        try:
            log_error(phone, str(e))
        except:
            pass

    return {"status": "ok"}


# ── Core message handler ───────────────────────────────────
async def handle_message(phone: str, message: str) -> str:

    # 1 — Emergency: always first, always fastest
    if is_emergency(message):
        print(f"  🚨 EMERGENCY DETECTED")
        return get_emergency_reply()

    # 2 — Special commands: reset, help
    command_reply = check_command(phone, message)
    if command_reply:
        return command_reply

    # 3 — Load session memory
    history = get_history(phone)
    print(f"  📚 History: {len(history)} messages")

    # 4 — RAG: find relevant guidelines
    rag_context = search(message)

    # 5 — AI response
    reply = get_ai_response(
        phone=phone,
        user_message=message,
        history=history,
        rag_context=rag_context
    )

    # 6 — Save to session
    add_exchange(phone, message, reply)
    print(f"  💾 Saved to session")

    return reply


# ── Image handler ──────────────────────────────────────────
def image_guidance() -> str:
    return (
        "🖼️ Aapne tasveer bheji.\n\n"
        "Main tasveer nahi dekh sakta — lekin aap *describe* kar sakte hain:\n\n"
        "Misaal:\n"
        "• 'Meri ungali par sujan aur lali hai'\n"
        "• 'Zakhm se pani aa raha hai'\n"
        "• 'Jild par daane nikle hain'\n\n"
        "Text ya voice mein batayein — main guide karunga.\n\n"
        "---\n"
        "_Yeh sirf informational guidance hai, doctor ka mutabadil nahi._"
    )


# ── Health check & stats ───────────────────────────────────
@app.get("/")
async def health():
    stats = get_today_stats()
    return {
        "status":    "triage-bot running ✓",
        "version":   "1.0.0",
        "model":     os.environ.get("OLLAMA_MODEL", "llama3.2"),
        "today":     stats
    }


@app.get("/stats")
async def stats():
    return get_today_stats()
