import asyncio
import edge_tts
import sounddevice as sd
import soundfile as sf
import tempfile
import os
import modules.listener as listener_module
from modules.logger_config import log_jarvis, log_errors

VOZ   = "es-MX-JorgeNeural"
RATE  = "+10%"

async def _generar_audio(texto: str, archivo: str):
    communicate = edge_tts.Communicate(texto, VOZ, rate=RATE)
    await communicate.save(archivo)

def hablar(texto: str):
    """Sintetiza y reproduce voz. Activa mute en listener durante reproducción."""
    print(f"🔊 Jarvis: {texto}")
    log_jarvis.info(f"RESPUESTA: {texto}")

    # Activar mute anti-bucle
    listener_module.jarvis_hablando = True

    try:
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
            temp_path = f.name

        asyncio.run(_generar_audio(texto, temp_path))

        data, samplerate = sf.read(temp_path)
        sd.play(data, samplerate)
        sd.wait()

    except Exception as e:
        log_errors.error(f"Error de síntesis de voz: {e}")
        print(f"⚠️ Error de voz: {e}")
    finally:
        # Desactivar mute
        listener_module.jarvis_hablando = False
        try:
            os.remove(temp_path)
        except:
            pass