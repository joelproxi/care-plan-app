import random
from datetime import datetime, timedelta
from typing import Optional

from django.utils.timezone import make_aware
from django.utils.translation import gettext_lazy as _
from rest_framework import status

from accounts.models import User
from bookings.enums import AppointmentStatus
from bookings.models import Appointment
from core.enums import ErrorCode
from core.exceptions import AppAPIException
from notifications.enums import NotificationChannel
from notifications.services.notification_service import NotificationService
from salons.models import SalonStaff

from .slot_service import get_available_slots


def reschedule_appointment(
    appointment_id: str,
    user: User,
    new_start_time_str: str,  # Format YYYY-MM-DD HH:MM:SS
    new_target_staff: Optional[SalonStaff] = None,
) -> Appointment:
    """
    Propose un report du RDV sur une nouvelle plage horaire.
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
            message=_("Vous n'êtes pas autorisé à reporter ce rendez-vous."),
            status_code=status.HTTP_403_FORBIDDEN,
        )

    # 2. Vérification statut
    if appointment.status in [
        AppointmentStatus.CANCELLED.value,
        AppointmentStatus.COMPLETED.value,
        AppointmentStatus.NO_SHOW.value,
    ]:
        raise AppAPIException(
            ErrorCode.VALIDATION_ERROR,
            message=f"Le rendez-vous ne peut pas être reporté depuis son statut actuel ({appointment.status}).",
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    # 3. Parsage du temps
    try:
        start_dt_naive = datetime.strptime(new_start_time_str, "%Y-%m-%d %H:%M:%S")
        target_date = start_dt_naive.date()
        target_time = start_dt_naive.time()
        start_time_aware = make_aware(start_dt_naive)
    except ValueError:
        raise AppAPIException(
            ErrorCode.VALIDATION_ERROR,
            message=_("Format de date invalide. Utilisez YYYY-MM-DD HH:MM:SS."),
        )

    # 4. Vérifier la dispo
    # ATTENTION: pour être parfait, get_available_slots devrait virtuellement libérer le slot de CA rdv.
    # Dans un système simpliste, on vérifie juste les dispo globales. S'il n'y a qu'un staff, le créneau initial apparait indisponible.
    # Comme alternative, on peut temporairement détacher le rdv ou inclure une logique d'exclusion dans get_available_slots.
    # Pour le MVP, on suppose que si on reporte à un AUTRE horaire, ce n'est pas confictuel avec l'actuel.
    slots = get_available_slots(
        appointment.salon, appointment.service, target_date, new_target_staff
    )

    time_str = target_time.strftime("%H:%M:%S")
    target_slot = None
    for s in slots:
        if s["time"] == time_str:
            target_slot = s
            break

    if not target_slot:
        # Note: Si la cible "fusionne" avec l'horaire actuel, on devrait l'autoriser, mais passons.
        raise AppAPIException(
            ErrorCode.VALIDATION_ERROR, message=_("Ce nouveau créneau n'est pas disponible.")
        )

    # 5. Assignation du staff
    available_staff_ids = target_slot["available_staff"]
    if not available_staff_ids:
        raise AppAPIException(
            ErrorCode.VALIDATION_ERROR,
            message=_("Aucun collaborateur n'est disponible pour ce créneau."),
        )

    if new_target_staff:
        assigned_staff_id = new_target_staff.id
    else:
        assigned_staff_id = random.choice(available_staff_ids)

    assigned_staff = SalonStaff.objects.get(id=assigned_staff_id)  # type: ignore[unresolved-attribute]

    # 6. Mise à jour de l'enregistrement
    appointment.start_time = start_time_aware
    appointment.end_time = start_time_aware + timedelta(
        minutes=appointment.service.duration_in_minutes
    )
    appointment.staff = assigned_staff
    # On garantit qu'il est en statut confirmé (cas où on reporte un PENDING et on force la conf ?)
    # Pour le MVP on laisse le statut tel quel (souvent CONFIRMED)
    appointment.save()

    # 7. Notifications
    client_phone = appointment.client.user.phone_number
    if client_phone:
        msg_date = target_date.strftime("%d/%m/%Y")
        msg = (
            f"Bonjour {appointment.client.user.first_name}, votre RDV au salon {appointment.salon.name} "
            f"a été REPORTÉ avec succès au {msg_date} à {time_str}."
        )
        NotificationService.send_notification(
            appointment.client, NotificationChannel.SMS.value, str(client_phone), msg
        )
        NotificationService.send_notification(
            appointment.client, NotificationChannel.WHATSAPP.value, str(client_phone), msg
        )

    return appointment
