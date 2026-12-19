"""
ARIA V2 - Ollama Provider (offline brain)
Runs local models when there is no internet. Starts the Ollama server automatically if it is installed
but not running, and falls back to the best locally installed model if the configured one is missing.
"""
import os
import shutil
import subprocess
import sys
import time
from typing import List, Dict, Any, Generator, Optional
try:
    import ollama
except ImportError:
    ollama = None

from core.config import config
from core.schemas import ChatMessage, ModelResponse, ToolCall
from models.providers.base_provider import BaseProvider

# Best-first preference among common local models (quality + tool-calling support)
PREFERRED_LOCAL_MODELS = ["llama3.1:8b", "qwen2.5:7b", "llama3.2:latest", "llama3.2:3b", "phi3:latest", "llama3.2:1b"]


class OllamaProvider(BaseProvider):
    def __init__(self):
        self.default_model = config.OFFLINE_MODEL
        self._server_checked = False
        self._installed: List[str] = []

    # ---------------------------------------------------------------- server + model selection
    @staticmethod
    def _model_names(listing) -> List[str]:
        models = getattr(listing, "models", None)
        if models is None and isinstance(listing, dict):
            models = listing.get("models", [])
        names = []
        for m in models or []:
            name = getattr(m, "model", None) or (m.get("model") or m.get("name") if isinstance(m, dict) else None)
            if name:
                names.append(name)
        return names

    def _ensure_server(self) -> None:
        """Connect to Ollama; if it is installed but not running, start `ollama serve` in the background."""
        if not ollama:
            raise RuntimeError("Ollama library is not installed in this environment.")
        try:
            self._installed = self._model_names(ollama.list())
            self._server_checked = True
            return
        except Exception:
            if self._server_checked:
                raise RuntimeError("Ollama server is not reachable.")
        self._server_checked = True
        exe = shutil.which("ollama")
        if not exe and sys.platform == "win32":
            candidate = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "Ollama", "ollama.exe")
            exe = candidate if os.path.exists(candidate) else None
        if not exe:
            raise RuntimeError("Ollama is not installed (download it from ollama.com).")
        print("[Ollama: server not running - starting it in the background...]")
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0
        subprocess.Popen([exe, "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=flags)
        for _ in range(20):
            time.sleep(0.5)
            try:
                self._installed = self._model_names(ollama.list())
                print(f"[Ollama: online, {len(self._installed)} local model(s)]")
                return
            except Exception:
                continue
        raise RuntimeError("Started Ollama but it did not come online within 10 seconds.")

    def _pick_model(self, requested: Optional[str]) -> str:
        self._ensure_server()
        installed = self._installed
        wanted = requested or self.default_model

        def present(name: str) -> Optional[str]:
            for inst in installed:
                if inst == name or inst == f"{name}:latest" or inst.split(":")[0] == name:
                    return inst
            return None

        for candidate in [wanted, self.default_model, *PREFERRED_LOCAL_MODELS]:
            found = present(candidate) if candidate else None
            if found:
                if found != wanted:
                    print(f"[Ollama: '{wanted}' not installed - using local model '{found}']")
                return found
        if installed:
            return installed[0]
        raise RuntimeError("Ollama is running but no models are installed (try: ollama pull llama3.1:8b).")

    def _format_messages(self, messages: List[ChatMessage]) -> List[Dict[str, str]]:
        return [{"role": m.role.value, "content": m.content} for m in messages]

    def generate(self, messages: List[ChatMessage], model: Optional[str] = None, extra_kwargs: Optional[Dict[str, Any]] = None) -> str:
        if not ollama:
            raise RuntimeError("Ollama library is not installed in this environment.")
        model_name = self._pick_model(model)
        res = ollama.chat(model=model_name, messages=self._format_messages(messages))
        return res['message']['content']

    def generate_with_tools(self, messages: List[ChatMessage], model: Optional[str] = None, tools: List[Dict[str, Any]] = None, extra_kwargs: Optional[Dict[str, Any]] = None) -> ModelResponse:
        if not ollama:
            raise RuntimeError("Ollama library is not installed in this environment.")
        model_name = self._pick_model(model)
        formatted = self._format_messages(messages)
        try:
            res = ollama.chat(model=model_name, messages=formatted, tools=tools)
            msg = res.get('message', {})
            tool_calls = None
            if msg.get('tool_calls'):
                tool_calls = []
                for i, tc in enumerate(msg['tool_calls']):
                    fn = tc.get('function', {})
                    tool_calls.append(ToolCall(
                        id=f"ollama_tc_{i}",
                        name=fn.get('name', ''),
                        arguments=fn.get('arguments', {})
                    ))
            return ModelResponse(content=msg.get('content'), tool_calls=tool_calls)
        except Exception:
            content = self.generate(messages, model_name, extra_kwargs)
            return ModelResponse(content=content, tool_calls=None)

    def stream_generate(self, messages: List[ChatMessage], model: Optional[str] = None, extra_kwargs: Optional[Dict[str, Any]] = None) -> Generator[str, None, None]:
        model_name = self._pick_model(model)
        stream = ollama.chat(model=model_name, messages=self._format_messages(messages), stream=True)
        for chunk in stream:
            if 'message' in chunk and 'content' in chunk['message']:
                yield chunk['message']['content']

