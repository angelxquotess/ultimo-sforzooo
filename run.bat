@echo off
REM ============================================================
REM JARVIS DESKTOP - launcher Windows
REM ============================================================
setlocal

REM Vai nella cartella dello script
cd /d "%~dp0"

REM Crea venv se non esiste
if not exist "venv\Scripts\python.exe" (
    echo [setup] Creo ambiente virtuale Python...
    python -m venv venv
    if errorlevel 1 (
        echo ERRORE: serve Python 3.10+ installato e nel PATH.
        echo Scaricalo da https://www.python.org/downloads/
        pause
        exit /b 1
    )
)

REM Attiva venv
call venv\Scripts\activate.bat

REM Installa requirements solo la prima volta (file marker)
if not exist "venv\.installed" (
    echo [setup] Installo dipendenze, attendi qualche minuto...
    python -m pip install --upgrade pip
    REM PyAudio su Windows: usa pipwin per le wheel precompilate
    pip install pipwin
    pipwin install pyaudio
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ERRORE durante l'installazione delle dipendenze.
        pause
        exit /b 1
    )
    type nul > venv\.installed
)

REM Verifica .env
if not exist ".env" (
    echo.
    echo ATTENZIONE: file .env mancante.
    echo Copia .env.example in .env e compila le chiavi API.
    echo.
    copy .env.example .env
    notepad .env
)

REM Avvia Jarvis
python jarvis.py

pause
endlocal
