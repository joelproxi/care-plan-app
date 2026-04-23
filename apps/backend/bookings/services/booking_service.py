import random
from datetime import datetime, timedelta
from typing import Optional

from django.utils.timezone import make_aware
from django.utils.translation import gettext_lazy as _

from accounts.models import ClientProfile
from bookings.enums import AppointmentStatus
from bookings.models import Appointment
from core.enums import ErrorCode
from core.exceptions import AppAPIException
from notifications.enums import NotificationChannel
from notifications.services.notification_service import NotificationService
from payments.models import PaymentTransaction
from payments.services.payment_gateway import PaymentService
from salons.models import Salon, SalonStaff
from services.models import Service

from .slot_service import get_available_slots


def create_appointment(
    client: ClientProfile,
    salon: Salon,
    service: Service,
    start_time_str: str,  # Format YYYY-MM-DD HH:MM:SS
    notes: str = "",
    target_staff: Optional[SalonStaff] = None,
    payment_method: Optional[str] = None,
    payment_phone: Optional[str] = None,
) -> Appointment:
    """
    Crée une réservation. Confirme automatiquement (status = CONFIRMED par défaut dans le modèle).
    Assigne un Staff_id aléatoirement parmi les employés disponibles si non précisé ("Any Staff").
    """
    try:
        start_dt_naive = datetime.strptime(start_time_str, "%Y-%m-%d %H:%M:%S")
        target_date = start_dt_naive.date()
        target_time = start_dt_naive.time()
        start_time_aware = make_aware(start_dt_naive)
    except ValueError:
        raise AppAPIException(
            ErrorCode.VALIDATION_ERROR,
            message=_("Format de date invalide. Utilisez YYYY-MM-DD HH:MM:SS."),
        )

    # 1. Obtenir les disponibilités à cette date avec le slot_service
    slots = get_available_slots(salon, service, target_date, target_staff)

    # 2. Chercher si notre "time" précis est dans les disponibilités
    time_str = target_time.strftime("%H:%M:%S")
    target_slot = None
    for s in slots:
        if s["time"] == time_str:
            target_slot = s
            break

    if not target_slot:
        raise AppAPIException(
            ErrorCode.VALIDATION_ERROR, message=_("Ce créneau n'est plus disponible.")
        )

    # 3. Assigner le staff
    available_staff_ids = target_slot["available_staff"]
    if not available_staff_ids:
        raise AppAPIException(
            ErrorCode.VALIDATION_ERROR,
            message=_("Aucun collaborateur n'est disponible pour ce créneau."),
        )

    if target_staff:
        # On a déjà vérifié l'existence dans target_slot
        assigned_staff_id = target_staff.id
    else:
        # Arbitrairement, on prend le premier ou un au hasard pour équilibrer
        assigned_staff_id = random.choice(available_staff_ids)

    assigned_staff = SalonStaff.objects.get(id=assigned_staff_id)

    # 4. Calcul de l'heure de fin
    end_time_aware = start_time_aware + timedelta(minutes=service.duration_in_minutes)

    # 5. Création finale
    # Si on a un moyen de paiement, on crée en attente
    initial_status = (
        AppointmentStatus.PENDING.value if payment_method else AppointmentStatus.CONFIRMED.value
    )

    appointment = Appointment.objects.create(
        client=client,
        salon=salon,
        staff=assigned_staff,
        service=service,
        start_time=start_time_aware,
        end_time=end_time_aware,
        notes=notes,
        status=initial_status,
    )

    # 6. Processus Financier (Le cas échéant)
    if payment_method and payment_phone:
        transaction = PaymentTransaction.objects.create(
            appointment=appointment,
            amount=service.price,
            method=payment_method,
            phone_number=payment_phone,
        )
        is_paid = PaymentService.process_payment(transaction)

        if is_paid:
            appointment.status = AppointmentStatus.CONFIRMED.value
            appointment.save()
        else:
            appointment.status = AppointmentStatus.CANCELLED.value
            appointment.save()
            raise AppAPIException(
                ErrorCode.VALIDATION_ERROR,
                message=_("Le paiement Mobile Money a échoué. La réservation est annulée."),
            )

    # 7. Notifications (Synchrone pour MVP)
    client_phone = client.user.phone_number
    if client_phone:
        msg_date = target_date.strftime("%d/%m/%Y")
        msg = (
            f"Bonjour {client.user.first_name}, votre RDV au salon {salon.name} "
            f"le {msg_date} à {time_str} est confirmé."
        )
        NotificationService.send_notification(
            client, NotificationChannel.SMS.value, str(client_phone), msg
        )
        NotificationService.send_notification(
            client, NotificationChannel.WHATSAPP.value, str(client_phone), msg
        )

    return appointment
