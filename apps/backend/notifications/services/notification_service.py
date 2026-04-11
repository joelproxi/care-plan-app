from abc import ABC, abstractmethod
from typing import Any, Dict

from django.conf import settings

from notifications.enums import NotificationStatus
from notifications.models import NotificationLog


class NotificationProvider(ABC):
    @abstractmethod
    def send(self, notification_log: NotificationLog) -> Dict[str, Any]:
        """Envoie la notification et retourne la réponse de l'API provider."""
        pass


class MockNotificationProvider(NotificationProvider):
    """Provider de développement : simule l'envoi et marque comme succès."""

    def send(self, notification_log: NotificationLog) -> Dict[str, Any]:
        # En mode mock, on simule une réponse de succès.
        # Le fait de l'avoir en base de données permet de le voir dans le Django Admin
        return {"mocked": True, "status": "success", "message_id": "mock-12345"}


class NotificationService:
    @classmethod
    def get_provider(cls, channel: str) -> NotificationProvider:
        # En fonction de l'environnement DEV/PROD
        env_mode = getattr(settings, "ENV", "local")

        if env_mode == "local" or getattr(settings, "TESTING", False):
            return MockNotificationProvider()

        # Pour le futur MVP PROD (ex: AWSPinpointProvider pour SMS)
        # if channel == NotificationChannel.SMS.value:
        #     return AWSPinpointProvider()

        return MockNotificationProvider()

    @classmethod
    def send_notification(cls, client, channel: str, recipient: str, content: str):
        log = NotificationLog.objects.create(
            client=client,
            channel=channel,
            recipient=recipient,
            content=content,
            status=NotificationStatus.PENDING.value,
        )

        provider = cls.get_provider(channel)

        try:
            response = provider.send(log)
            log.status = NotificationStatus.SENT.value
            log.provider_response = response
        except Exception as e:
            log.status = NotificationStatus.FAILED.value
            log.provider_response = {"error": str(e)}

        log.save()
        return log
