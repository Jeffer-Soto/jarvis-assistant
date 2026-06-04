import os
import base64
from email.mime.text import MIMEText
import re
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/gmail.modify']
CREDENTIALS_PATH = "credentials.json"
TOKEN_PATH = "token.json"

def autenticar():
    """Autentica con Gmail y devuelve el servicio."""
    creds = None
    
    if os.path.exists(TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_PATH, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_PATH, "w") as token:
            token.write(creds.to_json())
    
    return build("gmail", "v1", credentials=creds)

def leer_correos(cantidad=5):
    """Lee los últimos correos no leídos."""
    try:
        service = autenticar()
        results = service.users().messages().list(
            userId="me", labelIds=["INBOX", "UNREAD"], maxResults=cantidad
        ).execute()
        
        mensajes = results.get("messages", [])
        if not mensajes:
            return "No tienes correos sin leer."
        
        resumen = []
        for msg in mensajes:
            detalle = service.users().messages().get(
                userId="me", id=msg["id"], format="metadata",
                metadataHeaders=["From", "Subject"]
            ).execute()
            
            headers = detalle["payload"]["headers"]
            asunto = next((h["value"] for h in headers if h["name"] == "Subject"), "Sin asunto")
            remitente = next((h["value"] for h in headers if h["name"] == "From"), "Desconocido")
            resumen.append(f"De: {remitente} | Asunto: {asunto}")
        
        return "\n".join(resumen)
    except Exception as e:
        return f"Error al leer correos: {e}"

def enviar_correo(destinatario, asunto, cuerpo):
    """Envía un correo."""
    try:
        service = autenticar()
        mensaje = MIMEText(cuerpo)
        mensaje["to"] = destinatario
        mensaje["subject"] = asunto
        
        raw = base64.urlsafe_b64encode(mensaje.as_bytes()).decode()
        service.users().messages().send(
            userId="me", body={"raw": raw}
        ).execute()
        
        return f"Correo enviado a {destinatario}."
    except Exception as e:
        return f"Error al enviar correo: {e}"
    
    # Agregar al final de gmail.py

_ultimo_correo_id = None

def resumir_ultimo_correo():
    """Lee el último correo y lo resume con IA."""
    from modules.brain import pensar
    global _ultimo_correo_id
    try:
        service = autenticar()
        results = service.users().messages().list(
            userId="me", labelIds=["INBOX"], maxResults=1
        ).execute()
        mensajes = results.get("messages", [])
        if not mensajes:
            return "No hay correos."

        _ultimo_correo_id = mensajes[0]["id"]
        detalle = service.users().messages().get(
            userId="me", id=_ultimo_correo_id, format="full"
        ).execute()

        headers = detalle["payload"]["headers"]
        asunto = next((h["value"] for h in headers if h["name"] == "Subject"), "Sin asunto")
        remitente = next((h["value"] for h in headers if h["name"] == "From"), "Desconocido")

        # Extraer cuerpo
        cuerpo = ""
        if "parts" in detalle["payload"]:
            for part in detalle["payload"]["parts"]:
                if part["mimeType"] == "text/plain":
                    import base64
                    data = part["body"].get("data", "")
                    cuerpo = base64.urlsafe_b64decode(data).decode("utf-8", errors="ignore")
                    break

        cuerpo_corto = cuerpo[:1000]
        resumen = pensar(f"Resume este correo en máximo 3 oraciones en español. De: {remitente}. Asunto: {asunto}. Contenido: {cuerpo_corto}")
        return f"Correo de {remitente}. {resumen}"

    except Exception as e:
        return f"Error al resumir: {e}"

def responder_ultimo_correo(instruccion):
    """Genera un borrador de respuesta y pide confirmación antes de enviar."""
    from modules.brain import pensar
    from modules.speaker import hablar
    from modules.listener import escuchar
    global _ultimo_correo_id

    try:
        service = autenticar()
        if not _ultimo_correo_id:
            results = service.users().messages().list(
                userId="me", labelIds=["INBOX"], maxResults=1
            ).execute()
            _ultimo_correo_id = results["messages"][0]["id"]

        detalle = service.users().messages().get(
            userId="me", id=_ultimo_correo_id, format="full"
        ).execute()
        headers = detalle["payload"]["headers"]
        remitente = next((h["value"] for h in headers if h["name"] == "From"), "")
        asunto = next((h["value"] for h in headers if h["name"] == "Subject"), "")

        borrador = pensar(f"Redacta una respuesta profesional en español para este correo. Instrucción: {instruccion}. Responder a: {remitente}. Asunto: {asunto}")

        hablar(f"Borrador listo. Voy a responderle a {remitente} diciendo: {borrador}. ¿Confirmas el envío? Di sí o no.")
        confirmacion = escuchar(duracion=4)

        if confirmacion and "sí" in confirmacion.lower() or "si" in confirmacion.lower():
            email_destino = re.search(r'<(.+?)>', remitente)
            email_destino = email_destino.group(1) if email_destino else remitente
            resultado = enviar_correo(email_destino, f"Re: {asunto}", borrador)
            hablar(resultado)
        else:
            hablar("Envío cancelado.")

    except Exception as e:
        hablar(f"Error al responder: {e}")