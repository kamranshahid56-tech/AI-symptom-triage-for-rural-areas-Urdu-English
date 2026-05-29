#Whisper audio transcription
# voice.py
import whisper
import requests
import os
import tempfile
from dotenv import load_dotenv




load_dotenv()

TOKEN = os.environ["WA_ACCESS_TOKEN"]

# Lazy load — only loads on first voice note, not at startup
_whisper_model = None

def get_whisper_model():
    global _whisper_model
    if _whisper_model is None:
        print("  Loading Whisper model (first voice note)...")
        _whisper_model = whisper.load_model("small")
        print("  ✓ Whisper model loaded")
    return _whisper_model


def get_audio_url(audio_id: str) -> str:
    """
    Step 1: Ask Meta for the actual download URL of a voice note.
    Meta doesn't give you the file directly — you request it by ID.
    """
    url = f"https://graph.facebook.com/v19.0/{audio_id}"
    headers = {"Authorization": f"Bearer {TOKEN}"}

    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()

    data = response.json()
    return data["url"]


def download_audio(download_url: str, dest_path: str):
    """
    Step 2: Download the .ogg audio file to a temp path.
    Meta requires auth header even for the download itself.
    """
    headers = {"Authorization": f"Bearer {TOKEN}"}
    response = requests.get(download_url, headers=headers,
                            timeout=30, stream=True)
    response.raise_for_status()

    with open(dest_path, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)


def transcribe(audio_path: str) -> str:
    """
    Step 3: Run Whisper on the audio file.
    language="ur" tells Whisper to expect Urdu.
    task="transcribe" keeps it in Urdu (vs "translate" which gives English).
    """
    model = get_whisper_model()   # loads only if not already loaded
    print("  🎙️ Transcribing audio...")
    result = model.transcribe(
        audio_path,
        language="ur",
        task="transcribe",
        fp16=False
    )
    text = result["text"].strip()
    print(f"  ✓ Transcribed: '{text}'")
    return text


def process_voice_note(audio_id: str) -> str:
    """
    Full pipeline: audio_id → Urdu text.
    This is the only function called from main.py.
    Uses a temp file that auto-deletes after transcription.
    """
    try:
        # Get download URL from Meta
        print(f"  📥 Getting audio URL for ID: {audio_id}")
        download_url = get_audio_url(audio_id)

        # Download to a temporary file
        with tempfile.NamedTemporaryFile(
            suffix=".ogg",
            delete=False
        ) as tmp:
            tmp_path = tmp.name

        download_audio(download_url, tmp_path)
        print(f"  ✓ Audio downloaded ({os.path.getsize(tmp_path)} bytes)")

        # Transcribe with Whisper
        text = transcribe(tmp_path)

        # Clean up temp file
        os.unlink(tmp_path)

        if not text:
            return None   # empty transcription

        return text

    except Exception as e:
        print(f"  ✗ Voice processing error: {e}")
        return None


# ── Direct test with a local audio file ───────────────────
if __name__ == "__main__":
    import sys

    # Test with a local .ogg or .mp3 file
    if len(sys.argv) > 1:
        audio_file = sys.argv[1]
        print(f"\nTranscribing: {audio_file}\n")
        model = get_whisper_model()
        result = model.transcribe(
            audio_file,
            language="ur",
            task="transcribe",
            fp16=False
        )
        print(f"Transcription: {result['text']}")
    else:
        print("Usage: python voice.py path/to/audio.ogg")
        print("\nWhisper model ready (lazy loads on first use) ✓")
        print("Ready to transcribe Urdu voice notes.")