"""
JARVIS DESKTOP - main loop.
Assistente vocale italiano con wake word, LLM context-aware, fuzzy app launcher.
"""
import re
import sys
import time
import webbrowser
import urllib.parse
import speech_recognition as sr

import config
from ai_brain import JarvisBrain
from voice import speak, listen_once, calibrate
import app_finder
import system_actions


WAKE_REGEX = re.compile(rf"\b{re.escape(config.WAKE_WORD)}\b", re.IGNORECASE)


def strip_wake_word(text: str) -> str:
    # Rimuovi prima occorrenza wake word e punteggiatura adiacente
    new = WAKE_REGEX.sub("", text, count=1).strip()
    new = re.sub(r"^[,\s.;:!?]+", "", new)
    return new


def handle_intent(brain: JarvisBrain, user_text: str):
    cls = brain.classify(user_text)
    intent = (cls.get("intent") or "chat").lower()

    if intent == "open_app":
        target = (cls.get("target") or "").strip()
        if not target:
            speak("Quale app vuoi aprire, capo?")
            return
        name, cmd = app_finder.find_app(target, brain=brain)
        if not cmd:
            speak(f"Non sono riuscito a trovare {target} sul sistema.")
            return
        ok = app_finder.launch(cmd)
        if ok:
            speak(f"Apro {name}.")
        else:
            speak(f"Ho trovato {name} ma non riesco a lanciarlo.")
        return

    if intent == "web_search":
        q = (cls.get("query") or user_text).strip()
        url = "https://www.google.com/search?q=" + urllib.parse.quote(q)
        webbrowser.open(url)
        speak(f"Cerco '{q}' su Google.")
        return

    if intent == "system":
        action = (cls.get("action") or "").strip()
        msg = system_actions.execute(action)
        speak(msg)
        return

    # chat libera (con memoria)
    reply = brain.chat(user_text)
    speak(reply)


def main():
    print("=" * 60)
    print(" JARVIS DESKTOP - assistente vocale italiano")
    print("=" * 60)

    try:
        mic = sr.Microphone()
    except Exception as e:
        print(f"[mic] microfono non disponibile: {e}")
        sys.exit(1)

    with mic as source:
        calibrate(source)

    brain = JarvisBrain()
    speak("Sistemi online. Jarvis a rapporto, signore. Cosa combiniamo oggi?")

    wake_required = config.WAKE_WORD_ENABLED
    print(f"[wake] modalita' wake word: {'ON (' + config.WAKE_WORD + ')' if wake_required else 'OFF (ascolto continuo)'}")
    print(f"[mic] in ascolto...")

    with mic as source:
        while True:
            try:
                text = listen_once(source, timeout=None, phrase_time_limit=10)
            except KeyboardInterrupt:
                print("\n[exit] arrivederci.")
                break
            except Exception as e:
                print(f"[mic] errore: {e}")
                time.sleep(0.5)
                continue

            if not text:
                continue

            print(f"> Tu: {text}")
            t_lower = text.lower()

            # Comandi rapidi per attivare/disattivare wake word a voce
            if any(p in t_lower for p in ["attiva wake word", "attiva parola di attivazione",
                                          "modalita wake word", "modalità wake word"]):
                wake_required = True
                speak(f"Modalita' wake word attivata. Chiamami con '{config.WAKE_WORD}'.")
                continue
            if any(p in t_lower for p in ["disattiva wake word", "disattiva parola di attivazione",
                                          "ascolto continuo"]):
                wake_required = False
                speak("Wake word disattivata. Ti ascolto sempre.")
                continue
            if any(p in t_lower for p in ["jarvis stop", "spegniti", "esci jarvis", "chiuditi"]):
                speak("A presto, capo.")
                break

            # Filtro wake word
            if wake_required:
                if not WAKE_REGEX.search(text):
                    # ignora, non era diretto a Jarvis
                    continue
                user_text = strip_wake_word(text)
                if not user_text:
                    speak("Sono qui, dimmi.")
                    continue
            else:
                user_text = strip_wake_word(text) if WAKE_REGEX.search(text) else text

            try:
                handle_intent(brain, user_text)
            except Exception as e:
                print(f"[err] handler: {e}")
                speak("Mi sa che qualcosa e' andato storto. Riprova.")


if __name__ == "__main__":
    main()
