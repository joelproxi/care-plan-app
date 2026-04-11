from datetime import date, datetime, time

import pytest

from bookings.services.booking_service import create_appointment
from bookings.services.slot_service import get_available_slots


@pytest.mark.django_db
class TestSlotGenerationAlgorithm:
    def test_salon_closed_no_slots(self, salon, service):
        """Si aucun SalonSchedule n'est défini pour ce jour (Lundi = idx 0) => aucun slot."""
        target_date = date(
            2026, 1, 6
        )  # Remplacer par un jour où le salon est censé être ouvert, mais ici il n'y a pas de setup
        slots = get_available_slots(salon, service, target_date)
        assert len(slots) == 0

    def test_available_slots_with_staff_schedules(
        self, salon, salon_staff_1, salon_staff_2, service, setup_schedules
    ):
        """Vérifie que les slots respectent les shifts de Staff1(09h-12h) et Staff2(14h-18h)."""
        # 2026-01-05 est un Lundi (weekday() == 0).
        target_date = date(2026, 1, 5)

        # Act
        slots = get_available_slots(salon, service, target_date)

        # Assert (chaque slot dure 30m, généré de 09h à 18h)
        # Staff1: 09:00, 09:30, 10:00, 10:30, 11:00, 11:30 (6 créneaux)
        # Staff2: 14:00, 14:30, 15:00, 15:30, 16:00, 16:30, 17:00, 17:30 (8 créneaux)
        # Au milieu: 12:00 -> 14:00 (personne)

        for slot in slots:
            slot_time = datetime.strptime(slot["time"], "%H:%M:%S").time()
            if time(9, 0) <= slot_time < time(12, 0):
                assert str(salon_staff_1.id) in slot["available_staff"]
            elif time(14, 0) <= slot_time < time(18, 0):
                assert str(salon_staff_2.id) in slot["available_staff"]
            else:
                pytest.fail(f"Le slot {slot_time} n'aurait pas dû être généré.")

        assert len(slots) > 0


@pytest.mark.django_db
class TestBookingService:
    def test_create_appointment_success_any_staff(
        self, client_profile, salon, salon_staff_1, service, setup_schedules
    ):
        """Réserve un RDV. L'employé est assigné automatiquement."""
        target_date = date(2026, 1, 5)

        appt = create_appointment(
            client=client_profile,
            salon=salon,
            service=service,
            start_time_str="2026-01-05 09:30:00",
        )

        assert appt.id is not None
        assert appt.staff == salon_staff_1  # Le seul testé dispo à 09:30
        assert appt.status == "CONFIRMED"

        # Vérifions que le slot n'est plus dispo s'il prend l'unique Staff dispo
        slots_after = get_available_slots(salon, service, target_date)
        # On verifie que 09:30 n'est plus dispo (staff1 est pris + on n'a que staff1 a cette heure)
        times = [s["time"] for s in slots_after]
        assert "09:30:00" not in times
