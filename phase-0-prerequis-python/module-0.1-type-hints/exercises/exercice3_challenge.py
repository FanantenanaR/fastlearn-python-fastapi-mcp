"""
Exercice 3 — Challenge : Système de Notification Typé

Objectif : Créer un système de notification extensible et entièrement typé.

Instructions :
1. Implémente les Protocol requis
2. Crée les types avec TypeVar et Generic
3. Implémente les handlers de notification
4. Assure-toi que le tout est 100% typé

Durée estimée : 45 minutes
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Generic, Literal, Optional, Protocol, TypeVar


# Types de notification
NotificationType = Literal["email", "sms", "push", "webhook"]
Priority = Literal["low", "medium", "high", "critical"]


# TODO: Définir le Protocol pour un handler de notification
class NotificationHandler(Protocol):
    """Un handler doit pouvoir envoyer une notification et vérifier sa disponibilité."""

    def send(self, recipient: str, subject: str, body: str) -> bool:
        """Envoie une notification. Retourne True si succès."""
        ...

    def is_available(self) -> bool:
        """Vérifie si le handler est disponible."""
        ...


# TODO: Implémente ces handlers
class EmailHandler:
    """Handler pour les emails."""

    def __init__(self, smtp_server: str, port: int = 587) -> None:
        self.smtp_server = smtp_server
        self.port = port
        self._sent: list[dict[str, str]] = []

    def send(self, recipient: str, subject: str, body: str) -> bool:
        # TODO: Simuler l'envoi (ajouter à self._sent)
        raise NotImplementedError

    def is_available(self) -> bool:
        # TODO: Toujours disponible si smtp_server est défini
        raise NotImplementedError

    def get_sent_count(self) -> int:
        return len(self._sent)


class SmsHandler:
    """Handler pour les SMS."""

    def __init__(self, api_key: str, sender_id: str = "FASTLEARN") -> None:
        self.api_key = api_key
        self.sender_id = sender_id
        self._sent: list[dict[str, str]] = []

    def send(self, recipient: str, subject: str, body: str) -> bool:
        # TODO: Simuler l'envoi (SMS = les 160 premiers caractères de body)
        raise NotImplementedError

    def is_available(self) -> bool:
        # TODO: Disponible si api_key n'est pas vide
        raise NotImplementedError


P = TypeVar("P")


@dataclass
class NotificationResult(Generic[P]):
    """Résultat d'une notification avec son payload original."""
    success: bool
    handler_type: NotificationType
    recipient: str
    payload: P
    sent_at: datetime = field(default_factory=datetime.now)
    error: Optional[str] = None


# TODO: Implémenter le NotificationService
class NotificationService:
    """Service centralisé de notifications."""

    def __init__(self) -> None:
        self._handlers: dict[NotificationType, NotificationHandler] = {}

    def register_handler(
        self,
        notification_type: NotificationType,
        handler: NotificationHandler,
    ) -> None:
        """TODO: Enregistre un handler pour un type de notification."""
        raise NotImplementedError

    def send(
        self,
        notification_type: NotificationType,
        recipient: str,
        subject: str,
        body: str,
        priority: Priority = "medium",
    ) -> NotificationResult[dict[str, str]]:
        """TODO: Envoie une notification via le handler approprié."""
        raise NotImplementedError

    def send_bulk(
        self,
        notification_type: NotificationType,
        recipients: list[str],
        subject: str,
        body: str,
    ) -> list[NotificationResult[dict[str, str]]]:
        """TODO: Envoie à plusieurs destinataires."""
        raise NotImplementedError

    def get_available_handlers(self) -> list[NotificationType]:
        """TODO: Retourne la liste des handlers disponibles."""
        raise NotImplementedError


# Tests — ne pas modifier
if __name__ == "__main__":
    service = NotificationService()
    email_handler = EmailHandler(smtp_server="smtp.example.com")
    sms_handler = SmsHandler(api_key="test-key-123")

    service.register_handler("email", email_handler)
    service.register_handler("sms", sms_handler)

    result = service.send(
        notification_type="email",
        recipient="alice@example.com",
        subject="Bienvenue !",
        body="Bonjour Alice, bienvenue sur FastLearn !",
        priority="high",
    )
    assert result.success
    assert result.recipient == "alice@example.com"
    print(f"✅ Send OK: {result.handler_type} à {result.recipient}")

    results = service.send_bulk(
        notification_type="sms",
        recipients=["0612345678", "0698765432"],
        subject="Alerte",
        body="Maintenance prévue ce soir.",
    )
    assert len(results) == 2
    assert all(r.success for r in results)
    print(f"✅ Bulk OK: {len(results)} SMS envoyés")

    available = service.get_available_handlers()
    assert "email" in available
    assert "sms" in available
    print(f"✅ Handlers disponibles: {available}")

    unavailable_handler = SmsHandler(api_key="")
    service.register_handler("sms", unavailable_handler)
    result_fail = service.send("sms", "0612345678", "Test", "Test")
    assert not result_fail.success
    print(f"✅ Handler indisponible détecté: error='{result_fail.error}'")

    print("\n🎉 Challenge réussi !")
