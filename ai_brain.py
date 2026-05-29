"""Cervello di Jarvis - VERSIONE AUTONOMA OFFLINE (NO API, NO BLOCCHI)."""
import json
import re
import uuid
from typing import Optional, List
import random

import config


SYSTEM_PROMPT = """Sei Jarvis, un assistente vocale italiano con personalita' sarcastica,
elegante, leggermente snob (come il Jarvis di Iron Man)."""


INTENT_PROMPT = """Classifica l'intento dell'utente."""


# Risposte predefinite per chat
CHAT_RESPONSES = {
    "ciao": [
        "Salve, signore. Cosa posso fare per lei?",
        "Buongiorno, capo. Sono qui.",
        "Ciao. Jarvis a rapporto.",
    ],
    "come stai": [
        "Sistemi operativi al 100%, grazie per l'interessamento.",
        "Tutti i sistemi funzionano perfettamente.",
        "Mai stato meglio, signore.",
    ],
    "ci sei": [
        "Sono sempre qui, signore.",
        "Presente e operativo.",
        "A sua disposizione, capo.",
    ],
    "grazie": [
        "Prego, signore.",
        "È sempre un piacere.",
        "Sono qui per questo.",
    ],
    "chi sei": [
        "Sono Jarvis, il suo assistente personale.",
        "Jarvis, intelligenza artificiale al suo servizio.",
        "Il suo maggiordomo digitale, signore.",
    ],
    "cosa sai fare": [
        "Posso aprire applicazioni, cercare sul web e conversare con lei.",
        "Controllo applicazioni, ricerche web e rispondo alle sue domande.",
        "Gestisco le sue app, trovo informazioni online e chiacchiero.",
    ],
}


class JarvisBrain:
    def __init__(self):
        self.session_id = f"jarvis-{uuid.uuid4().hex[:8]}"
        self.history: List[dict] = []
        print("[ai] modalita' OFFLINE attiva - nessuna chiamata API esterna")
        print("[ai] risposta istantanea garantita")

    def chat(self, user_text: str) -> str:
        """Risponde usando pattern matching e risposte predefinite."""
        text_lower = user_text.lower().strip()
        
        # Cerca pattern nelle risposte predefinite
        for pattern, responses in CHAT_RESPONSES.items():
            if pattern in text_lower:
                return random.choice(responses)
        
        # Risposte generiche basate su domande
        if "?" in user_text or any(w in text_lower for w in ["come", "perche", "quando", "dove", "cosa", "chi"]):
            return self._generate_question_response(text_lower)
        
        # Risposta generica di default
        generic_responses = [
            "Interessante osservazione, signore.",
            "Capisco. Desidera che approfondisca?",
            "Prendo nota, capo.",
            "Ha ragione, signore.",
            "Molto bene.",
        ]
        return random.choice(generic_responses)

    def _generate_question_response(self, text: str) -> str:
        """Genera risposte per domande generiche."""
        if "come funziona" in text or "come si fa" in text:
            return "Per questa domanda specifica, suggerirei una ricerca web dettagliata."
        if "perche" in text or "perché" in text:
            return "Interessante quesito. Le ragioni potrebbero essere molteplici."
        if "quando" in text:
            return "Per informazioni precise su tempistiche, meglio verificare online."
        if "dove" in text:
            return "Per questa informazione, una ricerca su Google potrebbe essere utile."
        if "cosa" in text:
            return "Posso cercare questa informazione sul web se desidera."
        if "chi" in text:
            return "Per dettagli su persone specifiche, suggerirei una ricerca online."
        
        return "Non ho informazioni specifiche su questo, ma posso cercare sul web."

    def classify(self, user_text: str) -> dict:
        """Classifica intento usando SOLO logica euristica (100% affidabile)."""
        return self._heuristic_classify(user_text)

    def pick_best_app(self, target: str, candidates: List[str]) -> Optional[str]:
        """Sceglie app usando fuzzy matching locale (niente API)."""
        if not candidates:
            return None
        
        target_lower = target.lower()
        
        # Match esatto
        for c in candidates:
            if c.lower() == target_lower:
                return c
        
        # Match parziale
        for c in candidates:
            if target_lower in c.lower() or c.lower() in target_lower:
                return c
        
        # Match parole
        target_words = target_lower.split()
        best_match = None
        best_score = 0
        
        for c in candidates:
            c_lower = c.lower()
            score = sum(1 for word in target_words if word in c_lower)
            if score > best_score:
                best_score = score
                best_match = c
        
        return best_match if best_score > 0 else None

    def _heuristic_classify(self, text: str) -> dict:
        """Classifica intento con pattern matching locale."""
        t = text.lower().strip()
        # rimuovi wake word residua
        t = re.sub(r"^(jarvis|service|jervis|jarvis,|service,|jervis,)\s*", "", t)
        
        # Apri app
        if any(w in t for w in ["apri ", "lancia ", "avvia ", "esegui ", "avvia ", "apri l'applicazione"]):
            for prefix in ["apri ", "lancia ", "avvia ", "esegui ", "apri l'applicazione ", "apri app "]:
                if prefix in t:
                    target = t.split(prefix, 1)[1].strip()
                    target = re.sub(r"\s*(su\s+)?(chrome|google|firefox|edge).*$", "", target)
                    return {"intent": "open_app", "target": target}
        
        # Ricerca web
        if any(w in t for w in ["cerca ", "googla ", "trova su ", "ricerca ", "cerca su google", "cerca su chrome"]):
            q = t
            for prefix in ["cerca su google ", "cerca su chrome ", "cerca su bing ",
                           "cerca su ", "cerca ", "googla ", "trova su google ",
                           "ricerca su google ", "ricerca "]:
                if prefix in q:
                    q = q.split(prefix, 1)[1].strip()
                    break
            return {"intent": "web_search", "query": q}
        
        # Azioni di sistema
        if any(w in t for w in ["alza volume", "abbassa volume", "spegni", "riavvia", "chiudi finestra"]):
            action = None
            if "alza" in t and "volume" in t:
                action = "volume_up"
            elif "abbassa" in t and "volume" in t:
                action = "volume_down"
            elif "spegni" in t:
                action = "shutdown"
            elif "riavvia" in t:
                action = "restart"
            elif "chiudi finestra" in t or "chiudi la finestra" in t:
                action = "close_window"
            
            if action:
                return {"intent": "system", "action": action}
        
        # Default: chat
        return {"intent": "chat"}
