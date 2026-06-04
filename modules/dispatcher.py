import re
from modules.speaker import hablar
from modules.brain import pensar
from modules.gmail import leer_correos, enviar_correo, resumir_ultimo_correo, responder_ultimo_correo
from modules.apps import abrir_app, cerrar_app
from modules.tasks import agregar_tarea, listar_tareas, completar_tarea
from modules.reminders import agregar_recordatorio
from datetime import datetime

def despachar(texto):
    """Enrutador central. Analiza el texto y llama al módulo correcto."""
    t = texto.lower().strip()

    # ── HORA Y FECHA ──────────────────────────────────────────
    if any(p in t for p in ["qué hora", "que hora", "qué día", "que dia", "fecha"]):
        ahora = datetime.now()
        hablar(f"Son las {ahora.strftime('%I:%M %p')} del {ahora.strftime('%A %d de %B')}")
        return

    # ── APLICACIONES ──────────────────────────────────────────
    if any(p in t for p in ["abre ", "abrir ", "abrí "]):
        for app in ["chrome", "spotify", "discord", "vscode", "steam",
                    "explorador", "descargas", "documentos", "notepad"]:
            if app in t:
                abrir_app(app)
                return

    if any(p in t for p in ["cierra ", "cerrar "]):
        for app in ["chrome", "spotify", "discord", "vscode", "steam"]:
            if app in t:
                cerrar_app(app)
                return

    # ── GMAIL ─────────────────────────────────────────────────
    if any(p in t for p in ["correo", "email", "mail"]):
        if any(p in t for p in ["leer", "tienes", "hay", "llegó", "llegaron", "nuevos", "lee"]):
            resultado = leer_correos()
            hablar(resultado)
            return
        if any(p in t for p in ["resumen", "resume", "resumir", "de qué trata"]):
            resultado = resumir_ultimo_correo()
            hablar(resultado)
            return
        if any(p in t for p in ["responde", "responder", "contesta"]):
            responder_ultimo_correo(t)
            return
        if any(p in t for p in ["enviar", "manda", "escribe", "envía"]):
            from modules.listener import escuchar
            hablar("¿A quién le envío el correo?")
            destinatario = escuchar(duracion=5)
            hablar("¿Cuál es el asunto?")
            asunto = escuchar(duracion=5)
            hablar("¿Qué mensaje le escribo?")
            cuerpo = escuchar(duracion=10)
            resultado = enviar_correo(destinatario, asunto, cuerpo)
            hablar(resultado)
            return

    # ── TAREAS ────────────────────────────────────────────────
    if any(p in t for p in ["recuerda ", "anota ", "tarea", "tareas", "pendiente"]):
        if any(p in t for p in ["qué tareas", "que tareas", "mis tareas", "listar"]):
            resultado = listar_tareas()
            hablar(resultado)
            return
        if any(p in t for p in ["marca", "completar", "completada", "listo", "hecha"]):
            numeros = re.findall(r'\d+', t)
            if numeros:
                resultado = completar_tarea(int(numeros[0]))
                hablar(resultado)
            return
        # Agregar tarea
        tarea = t.replace("recuerda", "").replace("anota", "").replace("tarea", "").strip()
        if tarea:
            resultado = agregar_tarea(tarea)
            hablar(resultado)
            return

    # ── RECORDATORIOS ─────────────────────────────────────────
    if any(p in t for p in ["recuérdame", "recuerdame", "avísame", "avisame"]):
        resultado = agregar_recordatorio(t)
        hablar(resultado)
        return

    # ── CALENDAR ──────────────────────────────────────────────
    if any(p in t for p in ["agenda", "calendario", "cita", "reunión", "reunion", "evento"]):
        hablar("El módulo de calendario estará disponible pronto.")
        return

    # ── IA GENERAL ────────────────────────────────────────────
    respuesta = pensar(texto)
    hablar(respuesta)