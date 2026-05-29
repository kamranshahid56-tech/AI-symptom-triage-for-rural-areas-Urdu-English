# check.py — run this to verify your environment
import sys

def test(name, fn):
    try:
        fn()
        print(f"  ✓ {name}")
    except Exception as e:
        print(f"  ✗ {name}: {e}")

print("\n🔍 Checking triage-bot environment...\n")

# 1. FastAPI
test("FastAPI", lambda: __import__("fastapi"))

# 2. Uvicorn
test("Uvicorn", lambda: __import__("uvicorn"))

# 3. Redis connection
def check_redis():
    import redis
    r = redis.Redis(host="localhost", port=6379)
    assert r.ping(), "Redis not responding"
test("Redis", check_redis)

# 4. Ollama
def check_ollama():
    import requests
    r = requests.get("http://localhost:11434/api/tags", timeout=3)
    assert r.status_code == 200, "Ollama not running"
test("Ollama", check_ollama)

# 5. ChromaDB
def check_chroma():
    import chromadb
    client = chromadb.Client()
    client.create_collection("test_col")
    client.delete_collection("test_col")
test("ChromaDB", check_chroma)

# 6. sentence-transformers
def check_embeddings():
    from sentence_transformers import SentenceTransformer
    m = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
    v = m.encode("test")
    assert len(v) > 0
test("sentence-transformers (Urdu embeddings)", check_embeddings)

# 7. faster-whisper
def check_whisper():
    import whisper
    # just import — don't load full model yet
test("faster-whisper", check_whisper)

# 8. dotenv
def check_env():
    from dotenv import load_dotenv
    load_dotenv()
    import os
    # just check it loads
test(".env / python-dotenv", check_env)

print("\n✅ All green = ready for Step 2")
print("❌ Any red = fix that before continuing\n")