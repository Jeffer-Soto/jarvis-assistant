import logging
import os
from datetime import datetime

os.makedirs("logs", exist_ok=True)

def _crear_logger(nombre, archivo, nivel=logging.INFO):
    logger = logging.getLogger(nombre)
    logger.setLevel(nivel)
    if not logger.handlers:
        handler = logging.FileHandler(f"logs/{archivo}", encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
        logger.addHandler(handler)
        # También mostrar en consola solo errores
        consola = logging.StreamHandler()
        consola.setLevel(logging.ERROR)
        consola.setFormatter(logging.Formatter("%(levelname)s | %(message)s"))
        logger.addHandler(consola)
    return logger

# Tres loggers independientes
log_jarvis   = _crear_logger("jarvis",   "jarvis.log")
log_errors   = _crear_logger("errors",   "errors.log",   logging.ERROR)
log_commands = _crear_logger("commands", "commands.log")