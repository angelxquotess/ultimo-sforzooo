"""Azioni di sistema (volume, shutdown, finestre)."""
import os
import platform
import subprocess


def execute(action: str) -> str:
    a = (action or "").strip().lower()
    win = platform.system() == "Windows"
    try:
        if a in ("volume_up", "alza_volume", "volumeup", "vol_up"):
            if win:
                _send_key("VK_VOLUME_UP", times=5)
            return "Volume su."
        if a in ("volume_down", "abbassa_volume", "volumedown", "vol_down"):
            if win:
                _send_key("VK_VOLUME_DOWN", times=5)
            return "Volume giu'."
        if a in ("mute", "muto", "silenzia"):
            if win:
                _send_key("VK_VOLUME_MUTE")
            return "Muto."
        if a in ("shutdown", "spegni", "power_off", "poweroff"):
            if win:
                subprocess.Popen("shutdown /s /t 30", shell=True)
            return "Spegnimento tra 30 secondi. Annulla con 'shutdown /a' se hai cambiato idea."
        if a in ("restart", "riavvia", "reboot"):
            if win:
                subprocess.Popen("shutdown /r /t 30", shell=True)
            return "Riavvio tra 30 secondi."
        if a in ("lock", "blocca", "lock_screen", "lockscreen", "blocca_schermo"):
            if win:
                subprocess.Popen("rundll32.exe user32.dll,LockWorkStation", shell=True)
            return "Pc bloccato."
        if a in ("close_window", "chiudi_finestra", "closewindow", "chiudi"):
            if win:
                _send_key("ALT_F4")
            return "Finestra chiusa."
    except Exception as e:
        return f"Azione di sistema fallita: {e}"
    return f"Azione non riconosciuta: {action}"


def _send_key(key: str, times: int = 1):
    """Invia tasti via ctypes su Windows."""
    if platform.system() != "Windows":
        return
    import ctypes
    VK = {
        "VK_VOLUME_UP": 0xAF,
        "VK_VOLUME_DOWN": 0xAE,
        "VK_VOLUME_MUTE": 0xAD,
    }
    if key == "ALT_F4":
        # ALT down, F4 down, F4 up, ALT up
        ctypes.windll.user32.keybd_event(0x12, 0, 0, 0)
        ctypes.windll.user32.keybd_event(0x73, 0, 0, 0)
        ctypes.windll.user32.keybd_event(0x73, 0, 2, 0)
        ctypes.windll.user32.keybd_event(0x12, 0, 2, 0)
        return
    code = VK.get(key)
    if code is None:
        return
    for _ in range(times):
        ctypes.windll.user32.keybd_event(code, 0, 0, 0)
        ctypes.windll.user32.keybd_event(code, 0, 2, 0)
