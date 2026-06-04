from abc import ABC, abstractmethod

class MessagingBase(ABC):
    """Interfaz base para todas las plataformas de mensajería."""

    @abstractmethod
    def leer_mensajes(self, limite=5):
        """Retorna los últimos mensajes."""
        pass

    @abstractmethod
    def enviar_mensaje(self, destinatario, mensaje):
        """Envía un mensaje."""
        pass

    @abstractmethod
    def responder_mensaje(self, mensaje_id, respuesta):
        """Responde un mensaje específico."""
        pass

    @abstractmethod
    def obtener_conversaciones(self):
        """Lista las conversaciones activas."""
        pass