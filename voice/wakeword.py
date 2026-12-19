"""
ARIA V2 - Wake Word Detection Engine
Two engines, chosen by config.WAKE_WORD_ENGINE:

  "vosk"         Offline speech recogniser (Vosk, trained on real human voices) restricted to a tiny
                 grammar of wake phrases ("hey aria", "hey arya", ...). Needs no training and copes
                 with real accents. Model folder: config.VOSK_MODEL_PATH (run scripts\\setup_vosk.bat once).
  "openwakeword" Neural wake-word classifier (config.WAKE_WORD_MODEL: built-in 'hey_jarvis' or a
                 custom .onnx). Used automatically if Vosk or its model is not available.
"""
import os
import json
import time
import threading
import numpy as np
from core.config import config
from core.state import runtime_state, AudioState


def vosk_ready() -> bool:
    if str(getattr(config, "WAKE_WORD_ENGINE", "")).lower() != "vosk":
        return False
    try:
        import vosk  # noqa: F401
    except ImportError:
        return False
    return os.path.isdir(config.VOSK_MODEL_PATH)


def active_wake_phrase() -> str:
    """Human-readable wake phrase for the engine that will actually run."""
    if vosk_ready():
        return config.WAKE_PHRASES[0].title()
    import re
    name = os.path.splitext(os.path.basename(config.WAKE_WORD_MODEL))[0]
    return re.sub(r"_v\d+(\.\d+)*$", "", name).replace("_", " ").title()


class WakeWordDetector:
    def __init__(self):
        self.threshold = config.WAKE_WORD_THRESHOLD
        self.wake_event = threading.Event()
        self._thread = None
        self._is_running = False

    # ------------------------------------------------------------------ shared helpers
    def _open_stream(self, audio, pyaudio, frames, state):
        try:
            return audio.open(format=pyaudio.paInt16, channels=1, rate=16000, input=True,
                              frames_per_buffer=frames)
        except Exception as e:
            if state["errors"] < 3:
                print(f"[WakeWord mic error] could not open microphone: {e}")
                state["errors"] += 1
            time.sleep(1.0)
            return None

    @staticmethod
    def _close(stream):
        if stream is not None:
            try:
                stream.stop_stream()
                stream.close()
            except Exception:
                pass
        return None

    def _fire(self, label, stream):
        print(f"\n🟢 [Wake Word Triggered! {label}]")
        runtime_state.is_mic_busy = True
        stream = self._close(stream)
        self.wake_event.set()
        time.sleep(0.5)
        while runtime_state.is_mic_busy:
            time.sleep(0.3)
        return stream

    # ------------------------------------------------------------------ engine: Vosk keyword spotting
    def _vosk_worker(self):
        import pyaudio
        from vosk import Model as VoskModel, KaldiRecognizer, SetLogLevel
        SetLogLevel(-1)
        model = VoskModel(config.VOSK_MODEL_PATH)
        phrases = [p.lower().strip() for p in config.WAKE_PHRASES if p.strip()]
        grammar = json.dumps(phrases + ["[unk]"])
        rec = KaldiRecognizer(model, 16000, grammar)
        rec.SetWords(True)

        debug = bool(getattr(config, "WAKE_WORD_DEBUG", False))
        min_conf = float(getattr(config, "WAKE_WORD_MIN_CONF", 0.6))
        audio = pyaudio.PyAudio()
        stream, state = None, {"errors": 0}
        self._is_running = True
        print(f"[WakeWord] Vosk engine listening for {phrases} (min confidence {min_conf}"
              f"{', debug ON' if debug else ''})")

        while self._is_running:
            if runtime_state.is_mic_busy:
                stream = self._close(stream)
                time.sleep(0.3)
                continue
            if stream is None:
                stream = self._open_stream(audio, pyaudio, 4000, state)
                if stream is None:
                    continue
                rec.Reset()
            try:
                data = stream.read(4000, exception_on_overflow=False)   # 0.25 s
                if not rec.AcceptWaveform(data):
                    continue
                res = json.loads(rec.Result())
                text = res.get("text", "").strip()
                if not text or text == "[unk]":
                    continue
                words = res.get("result", [])
                conf = min((w.get("conf", 1.0) for w in words), default=1.0)
                if debug:
                    print(f"   [WakeWord debug] heard: '{text}'  confidence {conf:.2f}")

                speaking = runtime_state.audio_state == AudioState.SPEAKING
                needed = max(min_conf, 0.85) if speaking else min_conf   # stricter while ARIA talks
                if any(p in text for p in phrases) and conf >= needed:
                    stream = self._fire(f"'{text}' (confidence {conf:.2f})", stream)
                    rec.Reset()
            except Exception as e:
                if state["errors"] < 3:
                    print(f"[WakeWord error] {type(e).__name__}: {e}")
                    state["errors"] += 1
                time.sleep(0.2)

    # ------------------------------------------------------------------ engine: openWakeWord classifier
    @staticmethod
    def _load_oww_model(Model):
        name = config.WAKE_WORD_MODEL
        try:
            return Model(wakeword_models=[name])
        except Exception as first_error:
            try:
                from openwakeword.utils import download_models
                target = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models", "openwakeword")
                os.makedirs(target, exist_ok=True)
                download_models(model_names=[name], target_directory=target)
                wake_file = next((os.path.join(target, f) for f in os.listdir(target)
                                  if f.startswith(name) and f.endswith(".onnx")), None)
                return Model(
                    wakeword_models=[wake_file],
                    inference_framework="onnx",
                    melspec_model_path=os.path.join(target, "melspectrogram.onnx"),
                    embedding_model_path=os.path.join(target, "embedding_model.onnx"),
                )
            except Exception as e:
                print(f"[WakeWord disabled: could not load '{name}' ({first_error}; {e}).]")
                return None

    def _oww_worker(self):
        try:
            from openwakeword.model import Model
            import pyaudio
        except ImportError:
            print("[WakeWord Warning: openwakeword or pyaudio not installed.]")
            return
        oww_model = self._load_oww_model(Model)
        if oww_model is None:
            return
        audio = pyaudio.PyAudio()
        stream, state = None, {"errors": 0}
        self._is_running = True
        debug = bool(getattr(config, "WAKE_WORD_DEBUG", False))
        peak, last_report = 0.0, time.time()
        print(f"[WakeWord] openWakeWord listening for '{config.WAKE_WORD_MODEL}' (threshold {self.threshold}"
              f"{', debug scores ON' if debug else ''})")

        while self._is_running:
            if runtime_state.is_mic_busy:
                stream = self._close(stream)
                time.sleep(0.3)
                continue
            if stream is None:
                stream = self._open_stream(audio, pyaudio, 1024, state)
                if stream is None:
                    continue
            try:
                raw = stream.read(1024, exception_on_overflow=False)
                prediction = oww_model.predict(np.frombuffer(raw, dtype=np.int16))
                max_score = max(prediction.values()) if prediction else 0
                if debug:
                    peak = max(peak, float(max_score))
                    if time.time() - last_report >= 2.0:
                        print(f"   [WakeWord debug] peak score last 2s: {peak:.3f}  (fires above {self.threshold})")
                        peak, last_report = 0.0, time.time()
                # While ARIA is talking, only a clear, deliberate wake word may interrupt it (barge-in).
                speaking = runtime_state.audio_state == AudioState.SPEAKING
                threshold = max(self.threshold, config.BARGE_IN_THRESHOLD) if speaking else self.threshold
                if max_score > threshold:
                    stream = self._fire(f"Score: {max_score:.2f}", stream)
            except Exception as e:
                if state["errors"] < 3:
                    print(f"[WakeWord error] {type(e).__name__}: {e}")
                    state["errors"] += 1
                time.sleep(0.2)

    # ------------------------------------------------------------------
    def start(self):
        if self._thread is not None and self._thread.is_alive():
            return
        if str(getattr(config, "WAKE_WORD_ENGINE", "")).lower() == "vosk" and not vosk_ready():
            print("[WakeWord] Vosk engine selected but not set up (run scripts\\setup_vosk.bat) - using openWakeWord.")
        target = self._vosk_worker if vosk_ready() else self._oww_worker
        self._thread = threading.Thread(target=target, daemon=True)
        self._thread.start()

# Global Wake Word Singleton
wake_word_detector = WakeWordDetector()
