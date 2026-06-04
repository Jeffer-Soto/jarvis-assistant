import sounddevice as sd
import soundfile as sf
import numpy as np
import tempfile
import os
import time
from faster_whisper import WhisperModel
from modules.logger_config import log_jarvis, log_errors

# ── Modelo ────────────────────────────────────────────────────────────────────
model = WhisperModel(
    "small",
    device="cpu",
    compute_type="int8",
    num_workers=2          # procesa en paralelo internamente
)

# ── Configuración de audio ────────────────────────────────────────────────────
DEVICE_ID    = 1           # Micrófono High Definition Audio
SAMPLE_RATE  = 16000
UMBRAL_VOZ   = 0.004       # Volumen mínimo para considerar que hay voz
SILENCIO_MS  = 800         # Milisegundos de silencio para cortar la grabación
MAX_SEGUNDOS = 10          # Duración máxima de captura por seguridad
CHUNK_MS     = 100         # Tamaño de cada bloque de monitoreo en ms

# ── Estado compartido (anti-bucle) ────────────────────────────────────────────
# main.py importa y modifica esta variable cuando Jarvis está hablando
jarvis_hablando = False

def _normalizar_audio(audio: np.ndarray) -> np.ndarray:
    """Normaliza el volumen del audio para mejorar la transcripción."""
    max_val = np.max(np.abs(audio))
    if max_val > 0:
        audio = audio / max_val * 0.95
    return audio

def escuchar(duracion=None) -> str:
    """
    Captura audio con VAD dinámico.
    Si duracion=None usa captura dinámica (recomendado).
    Si duracion=N graba exactamente N segundos (compatibilidad).
    """
    global jarvis_hablando

    # Si Jarvis está hablando no escucha
    if jarvis_hablando:
        return ""

    chunk_size = int(SAMPLE_RATE * CHUNK_MS / 1000)

    if duracion:
        # Modo compatibilidad — captura fija
        return _captura_fija(duracion)
    else:
        # Modo dinámico con VAD
        return _captura_dinamica(chunk_size)

def _captura_fija(duracion: int) -> str:
    """Captura de duración fija para compatibilidad con dispatcher."""
    print("🎙️  Escuchando...")
    try:
        audio = sd.rec(
            int(duracion * SAMPLE_RATE),
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="float32",
            device=DEVICE_ID
        )
        sd.wait()
    except Exception as e:
        log_errors.error(f"Error de micrófono (fijo): {e}")
        return ""

    volumen = np.abs(audio).mean()
    if volumen < UMBRAL_VOZ:
        return ""

    audio = _normalizar_audio(audio)
    return _transcribir(audio)

def _captura_dinamica(chunk_size: int) -> str:
    """
    Monitorea el micrófono continuamente.
    Inicia grabación cuando detecta voz.
    Para cuando detecta silencio sostenido.
    """
    global jarvis_hablando

    bloques_grabados = []
    grabando = False
    bloques_silencio = 0
    max_bloques_silencio = int(SILENCIO_MS / CHUNK_MS)
    max_bloques_total = int(MAX_SEGUNDOS * 1000 / CHUNK_MS)
    bloques_totales = 0

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32",
        device=DEVICE_ID,
        blocksize=chunk_size
    ) as stream:

        while bloques_totales < max_bloques_total:
            if jarvis_hablando:
                time.sleep(0.1)
                continue

            bloque, _ = stream.read(chunk_size)
            volumen = np.abs(bloque).mean()

            if volumen > UMBRAL_VOZ:
                if not grabando:
                    print("🎙️  Voz detectada...")
                    grabando = True
                bloques_grabados.append(bloque.copy())
                bloques_silencio = 0
                bloques_totales += 1
            elif grabando:
                bloques_grabados.append(bloque.copy())
                bloques_silencio += 1
                bloques_totales += 1
                if bloques_silencio >= max_bloques_silencio:
                    break

    if not bloques_grabados:
        return ""

    audio = np.concatenate(bloques_grabados, axis=0)
    volumen_total = np.abs(audio).mean()

    if volumen_total < UMBRAL_VOZ:
        return ""

    audio = _normalizar_audio(audio)
    return _transcribir(audio)

def _transcribir(audio: np.ndarray) -> str:
    """Transcribe el audio normalizado a texto."""
    try:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            sf.write(f.name, audio, SAMPLE_RATE)
            temp_path = f.name

        segments, info = model.transcribe(
            temp_path,
            language="es",
            beam_size=5,
            best_of=5,
            temperature=0.0,           # determinístico, más consistente
            condition_on_previous_text=False,
            vad_filter=True,
            vad_parameters=dict(
                min_silence_duration_ms=300,
                speech_pad_ms=200
            ),
            initial_prompt="Jarvis asistente personal. Comandos: abre chrome, lee correos, qué hora es, reproduce música."
        )

        texto = " ".join([seg.text for seg in segments]).strip()

        if texto:
            print(f"📝 Escuché: {texto}")
            log_jarvis.info(f"VOZ: {texto}")

        return texto

    except Exception as e:
        log_errors.error(f"Error al transcribir: {e}")
        return ""
    finally:
        try:
            os.remove(temp_path)
        except:
            pass