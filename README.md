# JARVIS DESKTOP

Assistente vocale italiano con personalita', wake word attivabile, apertura
intelligente di app (fuzzy + AI) e memoria conversazionale.

## Requisiti

- **Windows 10/11**
- **Python 3.10+** ([scaricalo qui](https://www.python.org/downloads/)) - durante
  l'installazione spunta "Add Python to PATH".
- Microfono funzionante.

## Installazione (1 minuto)

1. Estrai questa cartella dove preferisci (es. `C:\Jarvis`).
2. Apri il file **`run.bat`** con doppio click. Al primo avvio:
   - crea automaticamente un ambiente Python virtuale,
   - installa tutte le dipendenze (incluso PyAudio via `pipwin`),
   - apre il file `.env` con le impostazioni da compilare.
3. Compila il file `.env`:
   - **EMERGENT_LLM_KEY** = la tua universal key (consigliato, una sola chiave
     funziona per Gemini, Claude e GPT). Se non ce l'hai, inserisci una delle
     altre (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`).
   - **ELEVENLABS_API_KEY** = chiave da [elevenlabs.io](https://elevenlabs.io)
     se vuoi una voce naturale. Se la lasci vuota, Jarvis usera' la voce di
     sistema (pyttsx3).
   - **ELEVENLABS_VOICE_ID** = id voce ElevenLabs (la default va bene).
4. Salva e chiudi il blocco note. Jarvis parte automaticamente.

Per avviare Jarvis in futuro: doppio click su `run.bat`.

## Comandi vocali

- `Jarvis apri Spotify` -> apre Spotify
- `Jarvis apri chat gpt` -> apre ChatGPT (anche con errori di trascrizione)
- `Jarvis cerca come fare la carbonara` -> cerca su Google
- `Jarvis alza il volume` / `Jarvis abbassa il volume` / `Jarvis muto`
- `Jarvis spegni il pc` / `Jarvis blocca il pc`
- `Jarvis disattiva wake word` -> ascolto continuo
- `Jarvis attiva wake word` -> richiede "Jarvis" prima di ogni comando
- `Jarvis stop` -> chiude l'assistente

Per qualsiasi altra cosa, parla normalmente: Jarvis mantiene il contesto della
conversazione, quindi puoi dire "spiegamelo meglio" o "approfondisci" senza
ripetere l'argomento.

## Come trova le app

Jarvis cerca, in ordine:
1. **App comuni note** (Spotify, Chrome, Discord, Minecraft Launcher, ecc.) con
   percorsi e protocolli URI dedicati;
2. **Start Menu** (collegamenti .lnk utente + globali);
3. **App UWP/Store** (via `Get-StartApps` di PowerShell);
4. **Fuzzy match** con `rapidfuzz` (tollera errori di trascrizione);
5. **AI**: se nessun match e' sicuro, chiede al modello LLM di scegliere il
   candidato migliore tra quelli installati.

## Personalizzare la voce

Cambia `ELEVENLABS_VOICE_ID` con uno dei tuoi voice id da ElevenLabs. Puoi anche
clonare la tua voce sulla dashboard ElevenLabs e usare quel voice id qui.

## Problemi comuni

- **"No module named 'pyaudio'"**: chiudi tutto, elimina la cartella `venv` e
  riavvia `run.bat`.
- **Microfono non rilevato**: verifica nelle impostazioni audio di Windows che
  il microfono sia attivo e di default.
- **Voce ElevenLabs muta o errore**:
  - controlla i crediti del tuo account su [elevenlabs.io](https://elevenlabs.io/app/usage),
  - oppure lascia `ELEVENLABS_API_KEY` **vuota** nel `.env` per usare la voce di
    sistema (pyttsx3). Jarvis fa il fallback automatico anche se la chiave
    e' presente ma fallisce: dopo il primo errore passa a pyttsx3 per il
    resto della sessione, senza attese inutili.
