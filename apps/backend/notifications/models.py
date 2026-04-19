from django.db import models

from accounts.models import ClientProfile
from core.models import BaseModel

from .enums import NotificationChannel, NotificationStatus


class NotificationLog(BaseModel):
    client = models.ForeignKey(
        ClientProfile, on_delete=models.CASCADE, related_name="notifications"
    )
    channel = models.CharField(max_length=20, choices=NotificationChannel.choices())
    recipient = models.CharField(max_length=255, help_text="Numéro de téléphone ou device token")
    content = models.TextField()
    status = models.CharField(
        max_length=20,
        choices=NotificationStatus.choices(),
        default=NotificationStatus.PENDING.value,
    )
    provider_response = models.JSONField(
        null=True, blank=True, help_text="Réponse brute du fournisseur"
    )

    class Meta:
        db_table = "notification_logs"
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.channel}] To: {self.recipient} - {self.status}"
