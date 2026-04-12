from django.core.exceptions import ValidationError
from django.db import models

from accounts.models import ClientProfile
from core.models import BaseModel
from salons.models import Salon, SalonStaff
from services.models import Service

from .enums import AppointmentStatus


class SalonSchedule(BaseModel):
    """
    Horaires globaux d'ouverture d'un salon.
    Un enregistrement par jour de la semaine.
    """

    DAY_CHOICES = [
        (0, "Lundi"),
        (1, "Mardi"),
        (2, "Mercredi"),
        (3, "Jeudi"),
        (4, "Vendredi"),
        (5, "Samedi"),
        (6, "Dimanche"),
    ]
    salon = models.ForeignKey(Salon, on_delete=models.CASCADE, related_name="schedules")
    day_of_week = models.IntegerField(choices=DAY_CHOICES)
    opening_time = models.TimeField(null=True, blank=True)
    closing_time = models.TimeField(null=True, blank=True)
    is_closed = models.BooleanField(default=False)

    class Meta:
        db_table = "salon_schedules"
        unique_together = ("salon", "day_of_week")

    def clean(self):
        if not self.is_closed:
            if self.opening_time is None or self.closing_time is None:
                raise ValidationError(
                    "Opening and closing times must be set if the salon is not closed."
                )
            if self.opening_time >= self.closing_time:
                raise ValidationError("Opening time must be before closing time.")


class StaffSchedule(BaseModel):
    """
    Horaires spécifiques d'un employé.
    Permet la capacité simultanée.
    """

    DAY_CHOICES = SalonSchedule.DAY_CHOICES

    staff = models.ForeignKey(SalonStaff, on_delete=models.CASCADE, related_name="schedules")
    day_of_week = models.IntegerField(choices=DAY_CHOICES)
    start_time = models.TimeField(null=True, blank=True)
    end_time = models.TimeField(null=True, blank=True)
    is_off = models.BooleanField(default=False)

    class Meta:
        db_table = "staff_schedules"
        unique_together = ("staff", "day_of_week")

    def clean(self):
        if not self.is_off:
            if self.start_time is None or self.end_time is None:
                raise ValidationError("Start and end times must be set if the staff is working.")
            if self.start_time >= self.end_time:
                raise ValidationError("Start time must be before end time.")


class TimeOff(BaseModel):
    """
    Gestion des vacances, jours fériés, ou blocages ponctuels.
    """

    salon = models.ForeignKey(Salon, on_delete=models.CASCADE, related_name="time_offs")
    staff = models.ForeignKey(
        SalonStaff, on_delete=models.CASCADE, null=True, blank=True, related_name="time_offs"
    )
    start_datetime = models.DateTimeField()
    end_datetime = models.DateTimeField()
    reason = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = "time_offs"

    def clean(self):
        if self.start_datetime >= self.end_datetime:
            raise ValidationError("Start datetime must be before end datetime.")


class Appointment(BaseModel):
    """
    Rendez-vous du client.
    """

    client = models.ForeignKey(ClientProfile, on_delete=models.CASCADE, related_name="appointments")
    salon = models.ForeignKey(Salon, on_delete=models.CASCADE, related_name="appointments")
    # staff peut être NULL si le client choisit "N'importe qui" ou assigné aléatoirement
    staff = models.ForeignKey(
        SalonStaff, on_delete=models.SET_NULL, null=True, blank=True, related_name="appointments"
    )
    service = models.ForeignKey(Service, on_delete=models.RESTRICT, related_name="appointments")

    start_time = models.DateTimeField()
    end_time = models.DateTimeField()

    status = models.CharField(
        max_length=20,
        choices=AppointmentStatus.choices(),
        default=AppointmentStatus.CONFIRMED.value,  # Confirmation automatique
    )
    notes = models.TextField(blank=True, verbose_name="Notes pour le coiffeur")

    class Meta:
        db_table = "appointments"
        ordering = ["-start_time"]

    def clean(self):
        if self.start_time >= self.end_time:
            raise ValidationError("Start time must be before end time.")

    def __str__(self):
        return f"{self.client.user.first_name} - {self.service.name} @ {self.start_time}"
