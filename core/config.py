"""
ARIA V2 - Core Configuration System
Centralized, validated configuration with environment variable overrides.
"""
from typing import List, Optional
from pydantic import Field, AliasChoices
from pydantic_settings import BaseSettings, SettingsConfigDict
import os

class AriaConfig(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # --- Project Metadata ---
    PROJECT_NAME: str = "ARIA"
    VERSION: str = "2.0.0"
    ENVIRONMENT: str = "production"
    DEBUG: bool = False

    # --- Cloud API Keys ---
    GROQ_API_KEY: Optional[str] = None
    NIM_API_KEY: Optional[str] = None
    NIM_QWEN_API_KEY: Optional[str] = None
    NIM_GEMMA_API_KEY: Optional[str] = None
    NIM_VISION_API_KEY: Optional[str] = None
    DEEPSEEK_API_KEY: Optional[str] = None
    GEMINI_API_KEY: Optional[str] = None

    # --- Models ---
    FAST_CHAT_MODEL: str = "openai/gpt-oss-120b"  # Groq production model (qwen/qwen3.8-27b is preview-only)
    MAIN_BRAIN_MODEL: str = "openai/gpt-oss-120b"
    CODING_MODEL: str = "openai/gpt-oss-120b"     # Groq production model (free tier)
    REASONING_MODEL: str = "openai/gpt-oss-120b"  # Groq production model with built-in reasoning
    DEEPSEEK_CODING_MODEL: str = "deepseek-chat"         # used only if a paid DeepSeek key is set
    DEEPSEEK_REASONING_MODEL: str = "deepseek-reasoner"
    VISION_MODEL: str = "nvidia/nemotron-3.5-super-vl-120b-a12b"  # was meta/llama-3.2-11b-vision (retired)
    AUDIO_VISION_MODEL: str = "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning"  # was microsoft/phi-4-multimodal (retired)
    OFFLINE_MODEL: str = "llama3.1:8b"
    GEMINI_MODEL: str = "gemini-3.5-flash-lite"  # fastest Gemini; only used as last-resort fallback
    SAFETY_MODEL: str = "openai/gpt-oss-safeguard-20b"  # Groq safety model (primary)
    SAFETY_MODEL_NIM: str = "nvidia/llama-3.1-nemotron-safety-guard-8b-v3"  # NVIDIA backup

    # --- NVIDIA NIM Backup / Fallback Models (First-Party NVIDIA Models) ---
    NIM_BACKUP_CHAT_MODEL: str = "nvidia/nemotron-3.5-lightning-30b-a3b"
    NIM_BACKUP_CODE_MODEL: str = "nvidia/nemotron-3.5-super-vl-120b-a12b"
    NIM_BACKUP_REASONING_MODEL: str = "nvidia/nemotron-3.5-super-vl-120b-a12b"
    NIM_BACKUP_VISION_MODEL: str = "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning"

    # --- Voice Settings ---
    STT_PROVIDER: str = "groq"
    GROQ_STT_MODEL: str = "whisper-large-v3-turbo"
    VOICE_INPUT_MODEL: str = "small.en"
    # Wake word: uses the custom-trained models/wakeword/hey_aria.onnx automatically if present,
    # otherwise openWakeWord's built-in "hey_jarvis". You can also set a name or .onnx path in .env.
    WAKE_WORD_MODEL: str = (os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models", "wakeword", "hey_aria.onnx")
                            if os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models", "wakeword", "hey_aria.onnx"))
                            else "hey_jarvis")
    # 0.15 suits the built-in "hey_jarvis"; custom-trained models (sigmoid baked in) need ~0.5
    WAKE_WORD_THRESHOLD: float = 0.3 if WAKE_WORD_MODEL.endswith(".onnx") else 0.15  # tuned to the community hey_aria model + your voice
    # While ARIA is speaking, require a much clearer wake word so ARIA's own voice from the
    # speakers cannot trigger a false "barge-in" that cuts its reply off.
    BARGE_IN_THRESHOLD: float = 0.7
    WAKE_WORD_DEBUG: bool = False  # set True to print what the wake-word engine hears (for tuning)
    # Wake-word engine: "vosk" = offline speech recogniser listening only for WAKE_PHRASES (no training,
    # handles real accents); falls back to "openwakeword" automatically if Vosk is not set up.
    WAKE_WORD_ENGINE: str = "vosk"
    WAKE_PHRASES: List[str] = ["hey aria", "hey arya", "hi aria", "okay aria"]
    WAKE_WORD_MIN_CONF: float = 0.5  # your "hey arya" scored ~0.6; raise if it wakes up by itself
    VOSK_MODEL_PATH: str = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models", "vosk", "vosk-model-small-en-us-0.15")
    TTS_VOICE: str = "en-US-GuyNeural"
    AUDIO_SAMPLE_RATE: int = 16000
    AUDIO_NORMALIZATION: bool = True
    VAD_MIN_SILENCE_DURATION_MS: int = 500
    REVERB_DECAY_DELAY: float = 0.8  # Seconds to wait for physical speaker echo decay

    # --- Supabase & Storage ---
    SUPABASE_URL: Optional[str] = Field(default=None, validation_alias=AliasChoices("SUPABASE_URL", "NEXT_PUBLIC_SUPABASE_URL"))
    SUPABASE_KEY: Optional[str] = Field(default=None, validation_alias=AliasChoices("SUPABASE_KEY", "NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY", "NEXT_PUBLIC_SUPABASE_ANON_KEY"))
    SUPABASE_SERVICE_ROLE_KEY: Optional[str] = None
    LOCAL_DB_PATH: str = "aria_local_cache.db"
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    EMBEDDING_DIMENSION: int = 384

    # --- Discord OpenClaw ---
    DISCORD_BOT_TOKEN: Optional[str] = None
    DISCORD_ALLOWED_USER_IDS: List[int] = Field(default_factory=list)

    # --- Policy & Safety ---
    REQUIRE_CONFIRMATION_FOR_LEVEL_3: bool = True
    REQUIRE_CONFIRMATION_FOR_LEVEL_4: bool = True
    ENABLE_LLAMA_GUARD: bool = True
    MAX_TOOL_TIMEOUT_SECONDS: int = 30
    DEFAULT_USER_NAME: str = "Setty Bhavithav"

# Global Config Instance
config = AriaConfig()
