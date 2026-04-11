from datetime import date, datetime, time, timedelta
from typing import Dict, List, Optional

from django.utils.timezone import make_aware

from bookings.models import Appointment, AppointmentStatus, SalonSchedule, StaffSchedule, TimeOff
from salons.models import Salon, SalonStaff
from services.models import Service


def check_overlap(start1: datetime, end1: datetime, start2: datetime, end2: datetime) -> bool:
    """True si les deux périodes se chevauchent strictement."""
    return max(start1, start2) < min(end1, end2)


def generate_daily_slots(start_time: time, end_time: time, step_minutes: int = 30) -> List[time]:
    """Génère des créneaux (Time) toutes les X minutes entre start et end."""
    slots = []
    current_dt = datetime.combine(date.today(), start_time)
    end_dt = datetime.combine(date.today(), end_time)

    while current_dt < end_dt:
        slots.append(current_dt.time())
        current_dt += timedelta(minutes=step_minutes)
    return slots


def get_available_slots(
    salon: Salon, service: Service, target_date: date, target_staff: Optional[SalonStaff] = None
) -> List[Dict]:
    """
    Calcule les créneaux disponibles conditionnés au SalonSchedule, StaffSchedule,
    TimeOffs et Appointments existants.
    Retourne in liste de dict: [{"time": "10:00", "available_staff": [ID1, ID2]}]
    """
    day_idx = target_date.weekday()

    # 1. Vérifier si le salon est ouvert
    try:
        salon_schedule = SalonSchedule.objects.get(salon=salon, day_of_week=day_idx)
    except SalonSchedule.DoesNotExist:
        return []

    if (
        salon_schedule.is_closed
        or not salon_schedule.opening_time
        or not salon_schedule.closing_time
    ):
        return []

    # 2. Identifier le staff à évaluer
    if target_staff:
        staff_members = [target_staff]
    else:
        # Tout le staff actif du salon
        staff_members = list(salon.staff_members.all())

    if not staff_members:
        return []

    # 3. Récupérer les TimeOff du jour (Salon ou Staff)
    day_start = make_aware(datetime.combine(target_date, time.min))
    day_end = make_aware(datetime.combine(target_date, time.max))

    time_offs = TimeOff.objects.filter(
        salon=salon, start_datetime__lt=day_end, end_datetime__gt=day_start
    )

    # 4. Récupérer les Appointments existants
    appointments = Appointment.objects.filter(
        salon=salon,
        start_time__lt=day_end,
        end_time__gt=day_start,
        status__in=[AppointmentStatus.CONFIRMED, AppointmentStatus.PENDING],
    )

    # 5. Déterminer les horaires effectifs pour chaque employé
    staff_shifts = {}
    for staff in staff_members:
        try:
            s_schedule = StaffSchedule.objects.get(staff=staff, day_of_week=day_idx)
            if s_schedule.is_off or not s_schedule.start_time or not s_schedule.end_time:
                continue  # Ne travaille pas
            shift_start = s_schedule.start_time
            shift_end = s_schedule.end_time
        except StaffSchedule.DoesNotExist:
            # Fallback sur les horaires du salon
            shift_start = salon_schedule.opening_time
            shift_end = salon_schedule.closing_time

        staff_shifts[staff.id] = (shift_start, shift_end)

    if not staff_shifts:
        return []  # Personne ne travaille ce jour là

    # 6. Evaluation de chaque créneau selon la granularité (30 min par défaut pour générer)
    # Mais le blocage vérifie slot_start + duration
    duration = timedelta(minutes=service.duration_in_minutes)

    # On génère des potentiels slots de la journée sur l'horaire du salon
    potential_slots = generate_daily_slots(
        salon_schedule.opening_time, salon_schedule.closing_time, 30
    )

    available_slots = []

    for slot_time in potential_slots:
        slot_start_dt = make_aware(datetime.combine(target_date, slot_time))
        slot_end_dt = slot_start_dt + duration

        # Vérifier si ça déborde de la fermeture du salon
        closing_dt = make_aware(datetime.combine(target_date, salon_schedule.closing_time))
        if slot_end_dt > closing_dt:
            continue

        available_staff_for_slot = []

        for staff in staff_shifts.keys():
            shift_start, shift_end = staff_shifts[staff]
            shift_start_dt = make_aware(datetime.combine(target_date, shift_start))
            shift_end_dt = make_aware(datetime.combine(target_date, shift_end))

            # Vérifier si le staff travaille pendant cette période
            if slot_start_dt < shift_start_dt or slot_end_dt > shift_end_dt:
                continue

            # Vérifier les TimeOffs
            is_blocked = False
            for to in time_offs:
                if to.staff_id is None or str(to.staff_id) == str(staff):
                    if check_overlap(
                        slot_start_dt, slot_end_dt, to.start_datetime, to.end_datetime
                    ):
                        is_blocked = True
                        break
            if is_blocked:
                continue

            # Vérifier les Appointments
            for appt in appointments:
                if str(appt.staff_id) == str(staff):
                    if check_overlap(slot_start_dt, slot_end_dt, appt.start_time, appt.end_time):
                        is_blocked = True
                        break
            if is_blocked:
                continue

            # Si toutes les conditions sont réunies
            available_staff_for_slot.append(str(staff))

        if available_staff_for_slot:
            available_slots.append(
                {
                    "time": slot_time.strftime("%H:%M:%S"),
                    "available_staff": available_staff_for_slot,
                }
            )

    return available_slots
