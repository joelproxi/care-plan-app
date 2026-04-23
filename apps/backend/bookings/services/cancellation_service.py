from django.utils.translation import gettext_lazy as _
from rest_framework import status

from accounts.models import User
from bookings.enums import AppointmentStatus
from bookings.models import Appointment
from core.enums import ErrorCode
from core.exceptions import AppAPIException
from notifications.enums import NotificationChannel
from notifications.services.notification_service import NotificationService


def cancel_appointment(appointment_id: str, user: User, reason: str = "") -> Appointment:
    """
    Annule un rendez-vous (si permis) et notifie les partis.
    Seul le client concerné ou le personnel/owner du salon peut annuler.
    """
    try:
        appointment = Appointment.objects.get(id=appointment_id)
    except Appointment.DoesNotExist:  # type: ignore[unresolved-attribute]
        raise AppAPIException(
            ErrorCode.NOT_FOUND,
            message=_("Rendez-vous introuvable."),
            status_code=status.HTTP_404_NOT_FOUND,
        )

    # 1. Vérification des permissions
    is_client = hasattr(user, "client_profile") and appointment.client == user.client_profile
    is_salon_owner = (
        hasattr(user, "professional_profile")
        and appointment.salon.owner == user.professional_profile
    )
    is_staff = (
        hasattr(user, "professional_profile")
        and appointment.staff
        and appointment.staff.profile == user.professional_profile
    )

    if not (is_client or is_salon_owner or is_staff):
        raise AppAPIException(
            ErrorCode.PERMISSION_DENIED,
            message=_("Vous n'êtes pas autorisé à annuler ce rendez-vous."),
            status_code=status.HTTP_403_FORBIDDEN,
        )

    # 2. Vérification de l'état actuel
    if appointment.status in [
        AppointmentStatus.CANCELLED.value,
        AppointmentStatus.COMPLETED.value,
        AppointmentStatus.NO_SHOW.value,
    ]:
        raise AppAPIException(
            ErrorCode.VALIDATION_ERROR,
            message=(
                f"Le rendez-vous ne peut pas être annulé depuis son statut actuel "
                f"({appointment.status})."
            ),
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    # 3. Mise à jour du statut
    appointment.status = AppointmentStatus.CANCELLED.value
    if reason:
        appointment.notes = f"{appointment.notes}\n[ANNULÉ]: {reason}"
    appointment.save()

    # 4. Notifications
    client_phone = appointment.client.user.phone_number
    if client_phone:
        msg_date = appointment.start_time.astimezone().strftime("%d/%m/%Y")
        time_str = appointment.start_time.astimezone().strftime("%H:%M")
        msg = (
            f"Bonjour {appointment.client.user.first_name}, votre RDV au salon "
            f"{appointment.salon.name} le {msg_date} à {time_str} a été annulé."
        )
        NotificationService.send_notification(
            appointment.client, NotificationChannel.SMS.value, str(client_phone), msg
        )

    return appointment
