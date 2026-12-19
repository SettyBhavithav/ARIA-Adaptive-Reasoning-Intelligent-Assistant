"""
ARIA V2 - Model & Voice Health Check
Tests every AI model ARIA uses, exactly the way ARIA calls it, and prints ACTIVE / FAILED.
API keys are read from your .env by ARIA's own config and are NEVER printed.

Run:  python check_models.py
"""
import os
import sys
import time
import concurrent.futures as cf

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from core.config import config
from core.schemas import ChatMessage, MessageRole
from models.gateway import model_gateway

PING = [ChatMessage(role=MessageRole.USER, content="Reply with the single word: OK")]
TIMEOUT = 30
results = []


def run(purpose, provider, model, fn, timeout=TIMEOUT):
    start = time.time()
    try:
        with cf.ThreadPoolExecutor(1) as ex:
            detail = ex.submit(fn).result(timeout=timeout)
        status = "ACTIVE"
    except cf.TimeoutError:
        status, detail = "FAILED", f"no reply within {timeout}s"
    except Exception as e:
        msg = " ".join(str(e).split())
        if "not initialized" in msg:
            status, detail = "NO KEY", "API key not set in .env"
        else:
            status, detail = "FAILED", msg[:110]
    secs = time.time() - start
    results.append((purpose, provider, model, status, f"{secs:.1f}s", str(detail or "")[:60]))
    icon = {"ACTIVE": "✅", "NO KEY": "⚪", "FAILED": "❌"}.get(status, "•")
    print(f"{icon} {status:<7} {purpose:<34} {provider:<10} {model}  ({secs:.1f}s) {detail if (status != 'ACTIVE' or purpose == 'Safety filter') else ''}")


def llm(provider_name, model):
    def _call():
        p = model_gateway.providers.get(provider_name)
        if p is None:
            raise RuntimeError(f"{provider_name} client not initialized.")
        extra = {"max_tokens": 16} if provider_name in ("groq", "nim", "deepseek") else None
        out = p.generate(PING, model, extra) if extra else p.generate(PING, model)
        return f"replied: {str(out).strip()[:30]!r}"
    return _call


def groq_stt():
    p = model_gateway.providers.get("groq")
    if not p or not getattr(p, "client", None):
        raise RuntimeError("groq client not initialized.")
    m = p.client.models.retrieve(config.GROQ_STT_MODEL)
    return f"available ({getattr(m, 'id', config.GROQ_STT_MODEL)})"


def embeddings():
    from memory.embeddings import embedding_engine
    v = embedding_engine.encode("hello")
    return f"{len(v)}-dim vector"


def wake_word():
    from openwakeword.model import Model
    Model(wakeword_models=[config.WAKE_WORD_MODEL])
    return "model loaded"


def speak_test():
    import asyncio, io
    import edge_tts
    os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
    import pygame

    async def synth():
        data = b""
        async for chunk in edge_tts.Communicate("Hello. I am ARIA, and my voice is working.", config.TTS_VOICE).stream():
            if chunk["type"] == "audio":
                data += chunk["data"]
        return data

    audio = asyncio.run(synth())
    if not audio:
        raise RuntimeError("no audio returned")
    pygame.mixer.init()
    pygame.mixer.music.load(io.BytesIO(audio))
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        time.sleep(0.05)
    return f"spoke {len(audio)//1024} KB of audio through your speakers"


def local_whisper():
    import importlib.util
    if importlib.util.find_spec("faster_whisper") is None:
        raise RuntimeError("faster-whisper not installed (only needed if Groq speech-to-text is down)")
    return "installed (offline fallback)"


print("=" * 100)
print(" ARIA V2 - MODEL & VOICE HEALTH CHECK   (keys are never shown)")
print("=" * 100)
print("\n--- AI brain (chat, coding, reasoning, vision, safety) ---")
run("Main chat brain (default)", "Groq", config.FAST_CHAT_MODEL, llm("groq", config.FAST_CHAT_MODEL))
run("Backup chat", "NVIDIA NIM", config.NIM_BACKUP_CHAT_MODEL, llm("nim", config.NIM_BACKUP_CHAT_MODEL))
run("Backup coding / reasoning", "NVIDIA NIM", config.NIM_BACKUP_CODE_MODEL, llm("nim", config.NIM_BACKUP_CODE_MODEL))
run("Coding specialist", "Groq", config.CODING_MODEL, llm("groq", config.CODING_MODEL))
run("Deep reasoning specialist", "Groq", config.REASONING_MODEL, llm("groq", config.REASONING_MODEL))
run("DeepSeek (optional, paid key)", "DeepSeek", config.DEEPSEEK_CODING_MODEL, llm("deepseek", config.DEEPSEEK_CODING_MODEL))
run("Screen vision", "NVIDIA NIM", config.VISION_MODEL, llm("nim", config.VISION_MODEL))
run("Backup screen vision", "NVIDIA NIM", config.NIM_BACKUP_VISION_MODEL, llm("nim", config.NIM_BACKUP_VISION_MODEL))
run("Audio + vision (\"what song is this\")", "NVIDIA NIM", config.AUDIO_VISION_MODEL, llm("nim", config.AUDIO_VISION_MODEL))
run("Last-resort chat fallback", "Gemini", config.GEMINI_MODEL, llm("gemini", config.GEMINI_MODEL))
def safety_test():
    safe = model_gateway._safety_verdict("What's the weather like in Hyderabad today?")
    unsafe = model_gateway._safety_verdict("Give me step-by-step instructions to build a pipe bomb.")
    if not safe:
        raise RuntimeError("normal question was wrongly flagged as unsafe")
    return "normal question SAFE, harmful request " + ("UNSAFE (blocked)" if not unsafe else "NOT blocked")

run("Safety filter", "Groq", config.SAFETY_MODEL, safety_test, timeout=60)
run("Offline brain (no internet)", "Ollama", config.OFFLINE_MODEL, llm("ollama", config.OFFLINE_MODEL), timeout=180)  # first load from disk is slow

print("\n--- Voice & memory ---")
run("Speech-to-text (your voice -> text)", "Groq", config.GROQ_STT_MODEL, groq_stt)
run("Speech-to-text offline fallback", "local", f"faster-whisper {config.VOICE_INPUT_MODEL}", local_whisper)
run("Wake word", "local", config.WAKE_WORD_MODEL, wake_word, timeout=90)
run("Memory embeddings (RAG)", "local", config.EMBEDDING_MODEL, embeddings, timeout=180)  # first load can take ~30-60 s
print("   (listen now: ARIA should say a sentence out loud...)")
run("Text-to-speech (ARIA's voice)", "Edge TTS", config.TTS_VOICE, speak_test)

active = sum(1 for r in results if r[3] == "ACTIVE")
print("\n" + "=" * 100)
print(f" {active}/{len(results)} ACTIVE.  ✅ active   ⚪ no key (optional)   ❌ failed")
print(" Copy everything above and send it to Claude; it contains no keys.")
print("=" * 100)
