"""App finder Windows: scansiona Start Menu, registro, %PATH%, %APPDATA%, store apps.
Esposta come `find_app(name)` che ritorna una lista di candidati [(display_name, launch_command)].
"""
import os
import re
import sys
import glob
import platform
from pathlib import Path
from typing import List, Tuple

from rapidfuzz import process, fuzz


# Apps "comuni" mappate direttamente a comandi/URL/protocolli
WELL_KNOWN = {
    "chrome": ["start chrome", r"C:\Program Files\Google\Chrome\Application\chrome.exe",
               r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"],
    "firefox": ["start firefox", r"C:\Program Files\Mozilla Firefox\firefox.exe"],
    "edge": ["start msedge"],
    "spotify": ["start spotify:", r"%APPDATA%\Spotify\Spotify.exe",
                r"%LOCALAPPDATA%\Microsoft\WindowsApps\Spotify.exe"],
    "chatgpt": ["start https://chat.openai.com"],
    "whatsapp": ["start whatsapp:", r"%LOCALAPPDATA%\WhatsApp\WhatsApp.exe"],
    "telegram": [r"%APPDATA%\Telegram Desktop\Telegram.exe",
                 r"%LOCALAPPDATA%\Telegram Desktop\Telegram.exe"],
    "discord": [r"%LOCALAPPDATA%\Discord\Update.exe --processStart Discord.exe"],
    "steam": [r"C:\Program Files (x86)\Steam\steam.exe"],
    "instagram": ["start https://www.instagram.com"],
    "youtube": ["start https://www.youtube.com"],
    "minecraft": [r"%APPDATA%\.minecraft\launcher_profiles.json",
                  r"C:\XboxGames\Minecraft Launcher\Content\Minecraft.exe",
                  r"%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_8wekyb3d8bbwe\MinecraftLauncher.exe"],
    "minecraft launcher": [r"%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_8wekyb3d8bbwe\MinecraftLauncher.exe"],
    "esplora file": ["explorer"],
    "esplora risorse": ["explorer"],
    "file explorer": ["explorer"],
    "explorer": ["explorer"],
    "calcolatrice": ["calc"],
    "calculator": ["calc"],
    "blocco note": ["notepad"],
    "notepad": ["notepad"],
    "paint": ["mspaint"],
    "vs code": ["code"],
    "visual studio code": ["code"],
    "task manager": ["taskmgr"],
    "gestione attivita": ["taskmgr"],
    "cmd": ["start cmd"],
    "terminale": ["start wt"],
    "powershell": ["start powershell"],
    "impostazioni": ["start ms-settings:"],
    "settings": ["start ms-settings:"],
}


def _expand(p: str) -> str:
    return os.path.expandvars(os.path.expanduser(p))


def _scan_start_menu() -> List[Tuple[str, str]]:
    """Trova tutti i .lnk nei Start Menu (utente + globale)."""
    if platform.system() != "Windows":
        return []
    paths = [
        _expand(r"%APPDATA%\Microsoft\Windows\Start Menu\Programs"),
        _expand(r"%ProgramData%\Microsoft\Windows\Start Menu\Programs"),
    ]
    found = []
    for base in paths:
        if not os.path.isdir(base):
            continue
        for lnk in glob.iglob(os.path.join(base, "**", "*.lnk"), recursive=True):
            name = Path(lnk).stem
            # filtra cose tipo "Uninstall ..."
            if re.search(r"(uninstall|disinstalla|readme|leggimi|help|guida)", name, re.I):
                continue
            found.append((name, lnk))
    # dedup
    seen = set()
    out = []
    for name, path in found:
        if name.lower() in seen:
            continue
        seen.add(name.lower())
        out.append((name, path))
    return out


def _scan_uwp_apps() -> List[Tuple[str, str]]:
    """Scansiona le UWP/Store apps via PowerShell Get-StartApps."""
    if platform.system() != "Windows":
        return []
    try:
        import subprocess
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "Get-StartApps | ConvertTo-Json -Compress"],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode != 0:
            return []
        import json
        data = json.loads(result.stdout)
        if isinstance(data, dict):
            data = [data]
        out = []
        for item in data:
            name = item.get("Name", "").strip()
            appid = item.get("AppID", "").strip()
            if name and appid:
                # shell:AppsFolder\AppID per aprire UWP
                out.append((name, f"explorer shell:AppsFolder\\{appid}"))
        return out
    except Exception:
        return []


def _well_known_candidates(target: str) -> List[Tuple[str, str]]:
    """Mappa diretta per app comuni."""
    out = []
    key = target.lower().strip()
    if key in WELL_KNOWN:
        for cmd in WELL_KNOWN[key]:
            cmd_expanded = _expand(cmd) if "%" in cmd else cmd
            # se e' un path, verifica che esista (salvo varianti)
            if cmd_expanded.lower().startswith(("start ", "explorer", "calc", "notepad",
                                                "mspaint", "code", "taskmgr", "powershell")):
                out.append((key, cmd_expanded))
            elif os.path.exists(cmd_expanded):
                out.append((key, cmd_expanded))
            else:
                # path candidato non esiste, salta
                pass
        # se nessun path-based esiste, forza il primo comando "start"
        if not out:
            for cmd in WELL_KNOWN[key]:
                if cmd.startswith("start "):
                    out.append((key, cmd))
                    break
    return out


_cache_apps: List[Tuple[str, str]] = []


def get_all_apps() -> List[Tuple[str, str]]:
    """Restituisce e cacha la lista completa di tutte le app."""
    global _cache_apps
    if _cache_apps:
        return _cache_apps
    apps = []
    apps.extend(_scan_start_menu())
    apps.extend(_scan_uwp_apps())
    # aggiungi well-known come fallback
    for k in WELL_KNOWN:
        if not any(k.lower() == n.lower() for n, _ in apps):
            apps.append((k.title(), WELL_KNOWN[k][0]))
    _cache_apps = apps
    return apps


def find_app(target: str, brain=None) -> Tuple[str, str]:
    """Trova la migliore app per `target`. Ritorna (display_name, launch_command) oppure (None,None).
    `brain` opzionale: se passato, viene usato come fallback intelligente via LLM."""
    target = (target or "").strip()
    if not target:
        return None, None

    # 1) well-known diretto (match esatto)
    wk = _well_known_candidates(target)
    if wk:
        return wk[0]

    # 1b) well-known via fuzzy (tollera errori di trascrizione vocale)
    wk_keys = list(WELL_KNOWN.keys())
    wk_best = process.extractOne(target.lower(), wk_keys, scorer=fuzz.token_set_ratio)
    if wk_best and wk_best[1] >= 75:
        wk2 = _well_known_candidates(wk_best[0])
        if wk2:
            return wk2[0]
    wk_best2 = process.extractOne(target.lower(), wk_keys, scorer=fuzz.WRatio)
    if wk_best2 and wk_best2[1] >= 70:
        wk2 = _well_known_candidates(wk_best2[0])
        if wk2:
            return wk2[0]

    # 2) fuzzy match su tutte le app
    apps = get_all_apps()
    if not apps:
        return None, None
    names = [n for n, _ in apps]
    # token_set_ratio gestisce parole sparpagliate / sinonimi parziali
    best = process.extractOne(target, names, scorer=fuzz.token_set_ratio)
    if best and best[1] >= 78:
        name = best[0]
        cmd = next(c for n, c in apps if n == name)
        return name, cmd

    # 3) fuzzy con WRatio (piu' permissivo)
    best2 = process.extractOne(target, names, scorer=fuzz.WRatio)
    if best2 and best2[1] >= 72:
        name = best2[0]
        cmd = next(c for n, c in apps if n == name)
        return name, cmd

    # 4) LLM fallback - chiede al cervello AI di scegliere il candidato migliore
    if brain is not None:
        # Restringi a top-30 candidati semanticamente vicini per non saturare il prompt
        candidates = [n for n, _ in process.extract(target, names, scorer=fuzz.WRatio, limit=30)]
        chosen = brain.pick_best_app(target, candidates)
        if chosen:
            cmd = next(c for n, c in apps if n == chosen)
            return chosen, cmd

    # 5) ultima spiaggia: prova `start <target>`
    return target, f"start {target}"


def launch(launch_command: str) -> bool:
    """Esegue il comando di lancio. Ritorna True se ok."""
    import subprocess
    try:
        if platform.system() == "Windows":
            # usa shell=True per supportare 'start ...' e PATH
            subprocess.Popen(launch_command, shell=True)
        else:
            # in dev/Linux: prova xdg-open o stampa
            print(f"[launch-mock] {launch_command}")
        return True
    except Exception as e:
        print(f"[launch] errore: {e}")
        return False
