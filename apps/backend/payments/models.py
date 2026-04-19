from django.db import models

from bookings.models import Appointment
from core.models import BaseModel

from .enums import PaymentMethod, PaymentStatus


class PaymentTransaction(BaseModel):
    appointment = models.OneToOneField(
        Appointment, on_delete=models.CASCADE, related_name="payment"
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default="XAF")

    method = models.CharField(max_length=50, choices=PaymentMethod.choices())
    phone_number = models.CharField(
        max_length=20, help_text="Numéro utilisé pour le paiement Mobile Money"
    )

    status = models.CharField(
        max_length=20, choices=PaymentStatus.choices(), default=PaymentStatus.PENDING.value
    )

    provider_reference = models.CharField(
        max_length=255, null=True, blank=True, help_text="ID de transaction chez l'opérateur"
    )
    provider_response = models.JSONField(null=True, blank=True)

    class Meta:
        db_table = "payment_transactions"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.method} - {self.amount} {self.currency} - {self.status}"
