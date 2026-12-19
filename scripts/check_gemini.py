"""Quick Gemini-only test for ARIA. Your key is never printed.  Run: python check_gemini.py"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.config import config

key = config.GEMINI_API_KEY or ""
if not key or "your_" in key:
    print("⚪ No GEMINI_API_KEY found in .env (or the line still starts with #).")
    sys.exit(0)
print(f"Testing Gemini model '{config.GEMINI_MODEL}' with your key (ends in ...{key[-4:]})")
try:
    from google import genai
    from google.genai import types
    client = genai.Client(api_key=key, http_options=types.HttpOptions(timeout=30_000))
    start = time.time()
    res = client.models.generate_content(model=config.GEMINI_MODEL, contents="Reply with the single word: OK")
    print(f"✅ ACTIVE  Gemini {config.GEMINI_MODEL} replied {res.text.strip()[:30]!r} in {time.time()-start:.1f}s")
except Exception as e:
    msg = " ".join(str(e).split())[:300]
    print(f"❌ FAILED  {msg}")
    if "API_KEY_INVALID" in msg or "API key not valid" in msg:
        print("   -> The key is wrong. Copy it again from aistudio.google.com (Get API key).")
    elif "429" in msg or "RESOURCE_EXHAUSTED" in msg or "quota" in msg.lower():
        print("   -> Key works but the free quota is used up / not enabled for this model.")
    elif "404" in msg or "NOT_FOUND" in msg:
        print("   -> This model name is not available to your key.")
