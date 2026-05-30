"""External service integrations (WhatsApp, Voice, etc.)"""
from .whatsapp import send_text, extract_phone
from .voice import process_voice_note

__all__ = [
    "send_text",
    "extract_phone",
    "process_voice_note",
]
