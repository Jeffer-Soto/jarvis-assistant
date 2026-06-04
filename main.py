import time
import modules.listener as listener_module
from modules.listener import escuchar
from modules.speaker import hablar
from modules.dispatcher import despachar
from modules.logger_config import log_jarvis, log_commands, log_errors

# ── Aliases de activación ─────────────────────────────────────────────────────
ALIASES_ACTIVACION = [
    "jarvis", "jervis", "jarbis", "yarvis",
    "jarvi", "jarwis", "harvest", "jar"
]
PALABRA_SALIDA = "modo espera"
TIEMPO_CONVERSACION = 60   # segundos antes de volver a modo espera

def es_activacion(texto: str) -> bool:
    return any(alias in texto.lower() for alias in ALIASES_ACTIVACION)

def limpiar_activacion(texto: str) -> str:
    t = texto.lower()
    for alias in ALIASES_ACTIVACION:
        t = t.replace(alias, "")
    return t.strip()

def iniciar():
    log_jarvis.info("═══ Jarvis iniciado ═══")
    hablar("Sistemas en línea. Di mi nombre para activarme.")
    print("\n✅ Jarvis listo. Di 'Jarvis' para activar.\n")

    modo_activo    = False
    ultimo_comando = time.time()

    while True:
        try:
            texto = escuchar()

            if not texto:
                # Verificar expiración del modo conversación
                if modo_activo:
                    if time.time() - ultimo_comando > TIEMPO_CONVERSACION:
                        modo_activo = False
                        print("💤 Modo espera activado.")
                        log_jarvis.info("MODO: espera (timeout)")
                continue

            texto_lower = texto.lower().strip()

            # ── Salida / modo espera ──────────────────────────────────────
            if PALABRA_SALIDA in texto_lower:
                modo_activo = False
                hablar("Entrando en modo espera.")
                log_jarvis.info("MODO: espera (comando)")
                continue

            # ── Activación ───────────────────────────────────────────────
            if es_activacion(texto_lower):
                modo_activo    = True
                ultimo_comando = time.time()
                comando        = limpiar_activacion(texto_lower)
                log_jarvis.info("MODO: conversación activado")

                if len(comando) > 3:
                    log_commands.info(f"COMANDO: {comando}")
                    despachar(comando)
                else:
                    hablar("Sí, te escucho.")
                continue

            # ── Modo conversación activo ──────────────────────────────────
            if modo_activo:
                ultimo_comando = time.time()   # reinicia el timer
                log_commands.info(f"COMANDO: {texto}")
                despachar(texto)

        except KeyboardInterrupt:
            hablar("Hasta luego.")
            log_jarvis.info("═══ Jarvis detenido ═══")
            break
        except Exception as e:
            log_errors.error(f"Error en loop principal: {e}")
            print(f"⚠️ Error: {e}")
            continue

if __name__ == "__main__":
    iniciar()