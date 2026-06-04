import json
import os
from datetime import datetime

TASKS_PATH = "memory/tasks.json"

def cargar_tareas():
    if os.path.exists(TASKS_PATH):
        with open(TASKS_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def guardar_tareas(tareas):
    with open(TASKS_PATH, "w", encoding="utf-8") as f:
        json.dump(tareas, f, ensure_ascii=False, indent=2)

def agregar_tarea(descripcion):
    tareas = cargar_tareas()
    tarea = {
        "id": len(tareas) + 1,
        "descripcion": descripcion,
        "completada": False,
        "creada": datetime.now().strftime("%Y-%m-%d %H:%M")
    }
    tareas.append(tarea)
    guardar_tareas(tareas)
    return f"Tarea agregada: {descripcion}"

def listar_tareas():
    tareas = cargar_tareas()
    pendientes = [t for t in tareas if not t["completada"]]
    if not pendientes:
        return "No tienes tareas pendientes."
    resultado = f"Tienes {len(pendientes)} tareas pendientes: "
    resultado += ". ".join([f"Tarea {t['id']}: {t['descripcion']}" for t in pendientes])
    return resultado

def completar_tarea(id_tarea):
    tareas = cargar_tareas()
    for t in tareas:
        if t["id"] == id_tarea:
            t["completada"] = True
            guardar_tareas(tareas)
            return f"Tarea {id_tarea} marcada como completada."
    return f"No encontré la tarea número {id_tarea}."

def eliminar_tarea(id_tarea):
    tareas = cargar_tareas()
    tareas = [t for t in tareas if t["id"] != id_tarea]
    guardar_tareas(tareas)
    return f"Tarea {id_tarea} eliminada."