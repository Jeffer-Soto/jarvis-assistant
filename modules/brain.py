import json
import os
import urllib.request

HISTORY_PATH = "memory/history.json"

SYSTEM_PROMPT = """Eres un asistente personal inteligente llamado Jarvis.
IMPORTANTE: Siempre responde en español, sin excepción.
Vives en la computadora del usuario y hablas español de forma natural y conversacional.
Eres proactivo: si el usuario menciona un problema, sugieres soluciones.
Tus respuestas deben ser concisas (máximo 3 oraciones) a menos que te pidan más detalle."""

def cargar_historial():
    if os.path.exists(HISTORY_PATH):
        with open(HISTORY_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def guardar_historial(historial):
    with open(HISTORY_PATH, "w", encoding="utf-8") as f:
        json.dump(historial[-20:], f, ensure_ascii=False, indent=2)

def pensar(texto_usuario):
    historial = cargar_historial()
    historial.append({"role": "user", "content": texto_usuario})

    # Construir mensajes con sistema
    mensajes = [{"role": "system", "content": SYSTEM_PROMPT}] + historial

    # Llamar a Ollama local
    datos = json.dumps({
        "model": "llama3.1:8b",
        "messages": mensajes,
        "stream": False
    }).encode("utf-8")

    req = urllib.request.Request(
        "http://localhost:11434/api/chat",
        data=datos,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(req) as response:
        resultado = json.loads(response.read().decode("utf-8"))

    texto_respuesta = resultado["message"]["content"]
    historial.append({"role": "assistant", "content": texto_respuesta})
    guardar_historial(historial)

    return texto_respuesta