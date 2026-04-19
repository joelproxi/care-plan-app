import random
from datetime import datetime, timedelta
from typing import Optional

from django.utils.timezone import make_aware

from accounts.models import ClientProfile
from bookings.models import Appointment
from core.enums import ErrorCode
from core.exceptions import AppAPIException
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
            message="Format de date invalide. Utilisez YYYY-MM-DD HH:MM:SS.",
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
            ErrorCode.VALIDATION_ERROR, message="Ce créneau n'est plus disponible."
        )

    # 3. Assigner le staff
    available_staff_ids = target_slot["available_staff"]
    if not available_staff_ids:
        raise AppAPIException(
            ErrorCode.VALIDATION_ERROR,
            message="Aucun collaborateur n'est disponible pour ce créneau.",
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
    appointment = Appointment.objects.create(
        client=client,
        salon=salon,
        staff=assigned_staff,
        service=service,
        start_time=start_time_aware,
        end_time=end_time_aware,
        notes=notes,
    )

    return appointment
