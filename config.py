"""Carica configurazione da .env"""
import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).parent
ENV_PATH = ROOT / ".env"
if ENV_PATH.exists():
    load_dotenv(ENV_PATH)
else:
    load_dotenv()  # fallback su env di sistema


def _b(v: str, default: bool = False) -> bool:
    if v is None:
        return default
    return str(v).strip().lower() in ("1", "true", "yes", "y", "si", "sì", "on")


# --- LLM ---
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai").strip().lower()
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini").strip()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "").strip()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()

# --- ElevenLabs ---
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "").strip()
ELEVENLABS_VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM").strip()
ELEVENLABS_MODEL_ID = os.getenv("ELEVENLABS_MODEL_ID", "eleven_multilingual_v2").strip()
ELEVENLABS_STABILITY = float(os.getenv("ELEVENLABS_STABILITY", "0.45"))
ELEVENLABS_SIMILARITY = float(os.getenv("ELEVENLABS_SIMILARITY", "0.75"))
ELEVENLABS_STYLE = float(os.getenv("ELEVENLABS_STYLE", "0.30"))

# --- Wake word ---
WAKE_WORD_ENABLED = _b(os.getenv("WAKE_WORD_ENABLED", "true"), True)
WAKE_WORD = os.getenv("WAKE_WORD", "jarvis").strip().lower()

# --- Vari ---
STT_LANGUAGE = os.getenv("STT_LANGUAGE", "it-IT").strip()
MEMORY_TURNS = int(os.getenv("MEMORY_TURNS", "20"))


# Provider fallback order: prova prima quello scelto, poi gli altri
PROVIDER_FALLBACK = ["openai", "anthropic", "gemini"]
if LLM_PROVIDER in PROVIDER_FALLBACK:
    PROVIDER_FALLBACK.remove(LLM_PROVIDER)
    PROVIDER_FALLBACK.insert(0, LLM_PROVIDER)


# Default model per provider (MODELLI STABILI 2025)
DEFAULT_MODELS = {
    "gemini": "gemini-1.5-flash",
    "anthropic": "claude-3-5-sonnet-20241022",
    "openai": "gpt-4o-mini",
}


def llm_api_key(provider: str) -> str:
    """Ritorna la chiave API diretta per il provider (NO Emergent)"""
    return {
        "openai": OPENAI_API_KEY,
        "anthropic": ANTHROPIC_API_KEY,
        "gemini": GEMINI_API_KEY,
    }.get(provider, "")
