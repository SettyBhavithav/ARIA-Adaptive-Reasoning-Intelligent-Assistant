"""
One-time setup for ARIA's "Hey Aria" wake word (Vosk engine).
Downloads the small English Vosk speech model (~40 MB, Apache-2.0) from alphacephei.com
into models/vosk/ and checks that it loads.   Run: scripts\setup_vosk.bat
"""
import os, sys, zipfile, urllib.request

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(HERE, "models", "vosk")
NAME = "vosk-model-small-en-us-0.15"
URL = f"https://alphacephei.com/vosk/models/{NAME}.zip"
ZIP = os.path.join(DEST, NAME + ".zip")

try:
    import vosk
except ImportError:
    sys.exit("vosk is not installed. Run:  python -m pip install vosk")

os.makedirs(DEST, exist_ok=True)
if os.path.isdir(os.path.join(DEST, NAME)):
    print(f"Model already present: {os.path.join(DEST, NAME)}")
else:
    print(f"Downloading {URL}  (~40 MB)...")
    def hook(blocks, bs, total):
        if total > 0:
            print(f"\r  {min(100, blocks * bs * 100 // total)}%", end="", flush=True)
    urllib.request.urlretrieve(URL, ZIP, hook)
    print("\nExtracting...")
    with zipfile.ZipFile(ZIP) as z:
        z.extractall(DEST)
    os.remove(ZIP)

from vosk import Model, KaldiRecognizer, SetLogLevel
import json
SetLogLevel(-1)
m = Model(os.path.join(DEST, NAME))
KaldiRecognizer(m, 16000, json.dumps(["hey aria", "hey arya", "[unk]"]))
print("\nVosk model OK. ARIA will now listen for 'Hey Aria'. Start ARIA with start_aria.bat")
