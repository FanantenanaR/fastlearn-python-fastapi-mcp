"""
Solution Exercice 3 — Système de Notification Typé

Points clés :
- Protocol avec @runtime_checkable pour vérifier à l'exécution
- Generic[P] pour les résultats paramétrés
- Literal pour les types et priorités
- Composition plutôt qu'héritage
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Generic, Literal, Optional, Protocol, TypeVar, runtime_checkable


NotificationType = Literal["email", "sms", "push", "webhook"]
Priority = Literal["low", "medium", "high", "critical"]


@runtime_checkable
class NotificationHandler(Protocol):
    """Interface pour tous les handlers de notification."""

    def send(self, recipient: str, subject: str, body: str) -> bool: ...
    def is_available(self) -> bool: ...


class EmailHandler:
    """Handler email — simule l'envoi SMTP."""

    def __init__(self, smtp_server: str, port: int = 587) -> None:
        self.smtp_server = smtp_server
        self.port = port
        self._sent: list[dict[str, str]] = []

    def send(self, recipient: str, subject: str, body: str) -> bool:
        """Simule l'envoi d'un email."""
        if not self.is_available():
            return False
        self._sent.append({"to": recipient, "subject": subject, "body": body})
        print(f"  📧 Email → {recipient}: {subject}")
        return True

    def is_available(self) -> bool:
        """Disponible si le serveur SMTP est configuré."""
        return bool(self.smtp_server)

    def get_sent_count(self) -> int:
        return len(self._sent)


class SmsHandler:
    """Handler SMS — simule l'envoi via API."""

    def __init__(self, api_key: str, sender_id: str = "FASTLEARN") -> None:
        self.api_key = api_key
        self.sender_id = sender_id
        self._sent: list[dict[str, str]] = []

    def send(self, recipient: str, subject: str, body: str) -> bool:
        """Simule l'envoi d'un SMS (160 chars max)."""
        if not self.is_available():
            return False
        sms_body = body[:160]
        self._sent.append({"to": recipient, "body": sms_body})
        print(f"  📱 SMS → {recipient}: {sms_body[:50]}...")
        return True

    def is_available(self) -> bool:
        """Disponible si la clé API est non vide."""
        return bool(self.api_key)


P = TypeVar("P")


@dataclass
class NotificationResult(Generic[P]):
    """Résultat typé d'une notification."""
    success: bool
    handler_type: NotificationType
    recipient: str
    payload: P
    sent_at: datetime = field(default_factory=datetime.now)
    error: Optional[str] = None


class NotificationService:
    """Service centralisé — registre de handlers par type."""

    def __init__(self) -> None:
        self._handlers: dict[NotificationType, NotificationHandler] = {}

    def register_handler(
        self,
        notification_type: NotificationType,
        handler: NotificationHandler,
    ) -> None:
        """Enregistre ou remplace un handler."""
        self._handlers[notification_type] = handler
        print(f"✅ Handler '{notification_type}' enregistré")

    def send(
        self,
        notification_type: NotificationType,
        recipient: str,
        subject: str,
        body: str,
        priority: Priority = "medium",
    ) -> NotificationResult[dict[str, str]]:
        """Envoie via le handler approprié."""
        payload: dict[str, str] = {
            "type": notification_type,
            "recipient": recipient,
            "subject": subject,
            "priority": priority,
        }

        if notification_type not in self._handlers:
            return NotificationResult(
                success=False,
                handler_type=notification_type,
                recipient=recipient,
                payload=payload,
                error=f"Aucun handler pour '{notification_type}'",
            )

        handler = self._handlers[notification_type]

        if not handler.is_available():
            return NotificationResult(
                success=False,
                handler_type=notification_type,
                recipient=recipient,
                payload=payload,
                error="Handler indisponible",
            )

        success = handler.send(recipient, subject, body)
        return NotificationResult(
            success=success,
            handler_type=notification_type,
            recipient=recipient,
            payload=payload,
            error=None if success else "Échec d'envoi",
        )

    def send_bulk(
        self,
        notification_type: NotificationType,
        recipients: list[str],
        subject: str,
        body: str,
    ) -> list[NotificationResult[dict[str, str]]]:
        """Envoie à plusieurs destinataires."""
        return [
            self.send(notification_type, recipient, subject, body)
            for recipient in recipients
        ]

    def get_available_handlers(self) -> list[NotificationType]:
        """Retourne les handlers disponibles."""
        return [
            ntype
            for ntype, handler in self._handlers.items()
            if handler.is_available()
        ]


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

    unavailable_sms = SmsHandler(api_key="")
    service.register_handler("sms", unavailable_sms)
    result_fail = service.send("sms", "0612345678", "Test", "Test")
    assert not result_fail.success
    assert result_fail.error == "Handler indisponible"
    print(f"✅ Handler indisponible: error='{result_fail.error}'")

    print("\n🎉 Solution exercice 3 validée !")
