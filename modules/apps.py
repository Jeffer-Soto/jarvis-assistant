import subprocess
import psutil
import os

APPS = {
    "chrome":      r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "spotify":     r"C:\Users\Usuario\AppData\Roaming\Spotify\Spotify.exe",
    "discord":     r"C:\Users\Usuario\AppData\Local\Discord\Update.exe",
    "vscode":      r"C:\Users\Usuario\AppData\Local\Programs\Microsoft VS Code\Code.exe",
    "steam":       r"C:\Program Files (x86)\Steam\steam.exe",
    "explorador":  r"explorer.exe",
    "descargas":   r"explorer.exe C:\Users\Usuario\Downloads",
    "documentos":  r"explorer.exe C:\Users\Usuario\Documents",
    "notepad":     r"notepad.exe",
}

PROCESOS = {
    "chrome":   "chrome.exe",
    "spotify":  "Spotify.exe",
    "discord":  "Discord.exe",
    "vscode":   "Code.exe",
    "steam":    "steam.exe",
}

def abrir_app(nombre):
    from modules.speaker import hablar
    ruta = APPS.get(nombre)
    if not ruta:
        hablar(f"No conozco la aplicación {nombre}.")
        return
    try:
        subprocess.Popen(ruta, shell=True)
        hablar(f"Abriendo {nombre}.")
    except Exception as e:
        hablar(f"No pude abrir {nombre}.")
        print(f"Error: {e}")

def cerrar_app(nombre):
    from modules.speaker import hablar
    proceso = PROCESOS.get(nombre)
    if not proceso:
        hablar(f"No sé cómo cerrar {nombre}.")
        return
    cerrado = False
    for proc in psutil.process_iter(['name']):
        if proc.info['name'] == proceso:
            proc.kill()
            cerrado = True
    if cerrado:
        hablar(f"{nombre} cerrado.")
    else:
        hablar(f"{nombre} no estaba abierto.")