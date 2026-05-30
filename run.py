#!/usr/bin/env python3
"""
Entry point for Health Triage Bot
Run with: python run.py
"""
import uvicorn
import os
from dotenv import load_dotenv

load_dotenv()

if __name__ == "__main__":
    # Get configuration from environment
    host = os.environ.get("APP_HOST", "0.0.0.0")
    port = int(os.environ.get("APP_PORT", "8000"))
    reload = os.environ.get("APP_RELOAD", "false").lower() == "true"
    
    print(f"\n{'='*50}")
    print(f"Starting Health Triage Bot")
    print(f"  Host: {host}")
    print(f"  Port: {port}")
    print(f"  Reload: {reload}")
    print(f"{'='*50}\n")
    
    # Run the app
    uvicorn.run(
        "src.main:app",
        host=host,
        port=port,
        reload=reload
    )
