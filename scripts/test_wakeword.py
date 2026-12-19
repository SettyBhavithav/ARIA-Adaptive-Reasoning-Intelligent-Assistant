"""
ARIA wake-word test: records you saying each phrase, then scores the recording with
the built-in 'hey_jarvis' model and the custom 'hey_aria' model.  Run: python test_wakeword.py
"""
import os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import speech_recognition as sr
from openwakeword.model import Model

RESULT_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs", "wakeword_test_result.txt")
os.makedirs(os.path.dirname(RESULT_FILE), exist_ok=True)
_results = []
def log(line):
    print(line)
    _results.append(line)
    with open(RESULT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(_results) + "\n")

ARIA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models", "wakeword", "hey_aria.onnx")

def record(prompt, seconds=3):
    r = sr.Recognizer()
    with sr.Microphone(sample_rate=16000) as src:
        input(f"\n>>> Press Enter, then say:  {prompt}")
        print("    recording..."); audio = r.record(src, duration=seconds)
    pcm = np.frombuffer(audio.get_raw_data(convert_rate=16000, convert_width=2), dtype=np.int16)
    log(f"    got {len(pcm)/16000:.1f}s, loudness peak {np.abs(pcm).max()} (needs > ~2000)")
    return pcm

def score(model, pcm):
    model.reset()
    best = {}
    for i in range(0, len(pcm) - 1280, 1280):
        for k, v in model.predict(pcm[i:i+1280]).items():
            best[k] = max(best.get(k, 0.0), float(v))
    silence = np.zeros(16000 * 1, dtype=np.int16)          # flush the buffer
    for i in range(0, len(silence), 1280):
        for k, v in model.predict(silence[i:i+1280]).items():
            best[k] = max(best.get(k, 0.0), float(v))
    return best

print("Loading models...")
jarvis = Model(wakeword_models=["hey_jarvis"])
aria = Model(wakeword_models=[ARIA])
tests = ["Hey Jarvis", "Hey Aria   (the way you normally say it)", "Hey AH-ree-uh   (opera-style 'aria')", "a normal sentence, e.g. 'what time is it'"]
for t in tests:
    log(f"PHRASE: {t}")
    pcm = record(t)
    log(f"    hey_jarvis model: {max(score(jarvis, pcm).values()):.3f}   |   hey_aria model: {max(score(aria, pcm).values()):.3f}")
log("DONE")
print(f"\nDone. Results saved to {RESULT_FILE} - just tell Claude 'done'.")
input("Press Enter to close.")
