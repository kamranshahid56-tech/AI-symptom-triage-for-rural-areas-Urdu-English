# main.py
import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'  # Suppress TensorFlow warnings

import warnings
warnings.filterwarnings('ignore')  # Suppress deprecation warnings
# Add with other imports at top of main.py
from voice import process_voice_note
from fastapi import FastAPI, Request, Query
from dotenv import load_dotenv
from whatsapp import send_text, extract_phone
from session import get_history, add_exchange
from safety import is_emergency, get_emergency_reply
from ai import get_ai_response
from rag import search, build_knowledge_base
import os, json

load_dotenv()

app = FastAPI()
build_knowledge_base()
VERIFY_TOKEN = os.environ["WA_VERIFY_TOKEN"]


# ── Webhook verification (unchanged) ──────────────────────────
@app.get("/webhook")
async def verify_webhook(
    hub_mode:         str = Query(alias="hub.mode",        default=""),
    hub_challenge:    str = Query(alias="hub.challenge",    default=""),
    hub_verify_token: str = Query(alias="hub.verify_token", default="")
):
    if hub_mode == "subscribe" and hub_verify_token == VERIFY_TOKEN:
        print("✓ Webhook verified")
        return int(hub_challenge)
    return {"error": "verification failed"}


# ── Receive messages (Simplified Synchronous) ────────────────
@app.post("/webhook")
async def receive_message(request: Request):
    data = await request.json()

    try:
        entry = data["entry"][0]["changes"][0]["value"]
        if "messages" not in entry:
            return {"status": "ok"}

        msg   = entry["messages"][0]
        msg_id = msg["id"]  # Unique message ID from WhatsApp
        phone = extract_phone(msg["from"])
        mtype = msg["type"]

        # Check if we've already processed this message (idempotency)
        from session import is_message_processed, mark_message_processed
        if is_message_processed(msg_id):
            print(f"⏭️  Message {msg_id} already processed — skipping")
            return {"status": "ok"}

        print(f"\n📩 From: {phone} | Type: {mtype}")

        if mtype == "text":
            body = msg["text"]["body"]
            print(f"   Message: {body}")
            reply = await handle_message(phone, body)

        elif mtype == "audio":
            audio_id = msg["audio"]["id"]
            print(f"  🎙️ Voice note — ID: {audio_id}")

            send_text(phone,
                "🎙️ Aapka voice note mil gaya — transcribe ho raha hai...")

            transcribed = process_voice_note(audio_id)

            if transcribed:
                print(f"  ✓ Transcribed: '{transcribed}'")
                reply = await handle_message(phone, transcribed)
                reply = f"🎙️ *Aapne kaha:* _{transcribed}_\n\n{reply}"
            else:
                reply = ("Maafi chahta hoon — voice note samajh nahi aaya.\n"
                         "Meherbani karke dobara bolein ya text mein likhein.")

        else:
            reply = "Sirf text ya voice message bhejein. Shukriya."

        send_text(phone, reply)
        mark_message_processed(msg_id)  # Mark as processed after sending reply
        print(f"  ✓ Message {msg_id} marked as processed")

    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()

    return {"status": "ok"}



# ── Core message handler (unchanged) ───────────────────────────
async def handle_message(phone: str, message: str) -> str:
    # Step 1: Emergency check
    if is_emergency(message):
        print(f"  🚨 EMERGENCY DETECTED for {phone}")
        return get_emergency_reply()

    # Step 2: Load conversation history
    history = get_history(phone)
    print(f"  📚 History: {len(history)} messages loaded")

    rag_context = search(message)
    print(f"  🔍 RAG context retrieved: {len(rag_context)} characters")
    # Step 3: Get AI response
    reply = get_ai_response(
        phone=phone,
        user_message=message,
        history=history,
        rag_context=rag_context
    )

    # Step 4: Save this exchange to Redis
    add_exchange(phone, message, reply)
    print(f"  💾 Session saved")

    return reply

