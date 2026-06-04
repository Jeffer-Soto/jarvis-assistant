import json
import os
import re
import threading
import time
from datetime import datetime, timedelta

REMINDERS_PATH = "memory/reminders.json"

def cargar_recordatorios():
    if os.path.exists(REMINDERS_PATH):
        with open(REMINDERS_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def guardar_recordatorios(recordatorios):
    with open(REMINDERS_PATH, "w", encoding="utf-8") as f:
        json.dump(recordatorios, f, ensure_ascii=False, indent=2)

def agregar_recordatorio(texto):
    """Extrae tiempo del texto y programa el recordatorio."""
    minutos = None

    # Detectar minutos
    match = re.search(r'en (\d+) minuto', texto)
    if match:
        minutos = int(match.group(1))

    # Detectar horas
    match_hora = re.search(r'en (\d+) hora', texto)
    if match_hora:
        minutos = int(match_hora.group(1)) * 60

    if minutos:
        mensaje = re.sub(r'recuérdame|recuerdame|avísame|avisame|en \d+ (minuto|hora)s?', '', texto).strip()
        if not mensaje:
            mensaje = "Recordatorio"
        threading.Thread(
            target=_esperar_y_notificar,
            args=(minutos, mensaje),
            daemon=True
        ).start()
        unidad = "minuto" if minutos == 1 else "minutos"
        if minutos >= 60:
            horas = minutos // 60
            unidad = "hora" if horas == 1 else "horas"
            return f"Te recuerdo en {horas} {unidad}: {mensaje}"
        return f"Te recuerdo en {minutos} {unidad}: {mensaje}"

    return "No entendí cuándo quieres el recordatorio. Di por ejemplo: recuérdame llamar al banco en 30 minutos."

def _esperar_y_notificar(minutos, mensaje):
    time.sleep(minutos * 60)
    from modules.speaker import hablar
    hablar(f"Recordatorio: {mensaje}")