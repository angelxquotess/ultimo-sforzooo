"""Voce: STT (riconoscimento vocale) e TTS (ElevenLabs con fallback pyttsx3)."""
import io
import os
import tempfile
import threading
import speech_recognition as sr

import config

# --- TTS providers ---
_eleven_client = None
_eleven_disabled = False  # diventa True dopo il primo errore, evita retry inutili
_pyttsx_engine = None

try:
    from elevenlabs.client import ElevenLabs
    if config.ELEVENLABS_API_KEY:
        _eleven_client = ElevenLabs(api_key=config.ELEVENLABS_API_KEY)
except Exception as e:
    print(f"[tts] ElevenLabs non disponibile: {e}")
    _eleven_client = None

try:
    import pyttsx3
    _pyttsx_engine = pyttsx3.init()
    # Cerca voce italiana
    for v in _pyttsx_engine.getProperty("voices"):
        if any(t in (v.name or "").lower() + (v.id or "").lower() for t in ["italian", "italia", "it_", "it-"]):
            _pyttsx_engine.setProperty("voice", v.id)
            break
    _pyttsx_engine.setProperty("rate", 180)
except Exception as e:
    print(f"[tts] pyttsx3 non disponibile: {e}")
    _pyttsx_engine = None


def _play_mp3_bytes(data: bytes):
    """Riproduce un blob mp3 usando pygame.mixer."""
    import pygame
    if not pygame.mixer.get_init():
        pygame.mixer.init()
    # scrive su file temporaneo (pygame ha bisogno di file path o BytesIO)
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    try:
        tmp.write(data)
        tmp.close()
        pygame.mixer.music.load(tmp.name)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(20)
    finally:
        try:
            os.unlink(tmp.name)
        except Exception:
            pass


def speak(text: str):
    """Sintetizza e riproduce. Usa ElevenLabs se configurato, altrimenti pyttsx3."""
    text = (text or "").strip()
    if not text:
        return
    if _eleven_client is not None:
        try:
            from elevenlabs import VoiceSettings
            audio_iter = _eleven_client.text_to_speech.convert(
                text=text,
                voice_id=config.ELEVENLABS_VOICE_ID,
                model_id=config.ELEVENLABS_MODEL_ID,
                voice_settings=VoiceSettings(
                    stability=config.ELEVENLABS_STABILITY,
                    similarity_boost=config.ELEVENLABS_SIMILARITY,
                    style=config.ELEVENLABS_STYLE,
                    use_speaker_boost=True,
                ),
            )
            data = b"".join(audio_iter)
            _play_mp3_bytes(data)
            return
        except Exception as e:
            print(f"[tts] ElevenLabs fail, fallback pyttsx3: {e}")

    if _pyttsx_engine is not None:
        try:
            _pyttsx_engine.say(text)
            _pyttsx_engine.runAndWait()
        except Exception as e:
            print(f"[tts] pyttsx3 errore: {e}")
            print(f"< Jarvis: {text}")
    else:
        print(f"< Jarvis: {text}")


# --- STT ---
_recognizer = sr.Recognizer()
_recognizer.dynamic_energy_threshold = True
_recognizer.pause_threshold = 0.8


def calibrate(mic):
    print("[mic] calibrazione rumore di fondo...")
    _recognizer.adjust_for_ambient_noise(mic, duration=1.2)
    print("[mic] pronto.")


def listen_once(mic, timeout: float = None, phrase_time_limit: float = 8.0) -> str:
    """Ascolta una frase e restituisce testo (stringa vuota se fallisce)."""
    try:
        audio = _recognizer.listen(mic, timeout=timeout, phrase_time_limit=phrase_time_limit)
    except sr.WaitTimeoutError:
        return ""
    except Exception:
        return ""
    try:
        text = _recognizer.recognize_google(audio, language=config.STT_LANGUAGE)
        return text.strip()
    except sr.UnknownValueError:
        return ""
    except sr.RequestError as e:
        print(f"[stt] errore servizio: {e}")
        return ""
