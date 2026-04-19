import pytest
from django.urls import reverse
from django.utils.timezone import make_aware
from rest_framework import status
from datetime import datetime, time

from bookings.enums import AppointmentStatus
from bookings.models import Appointment

import pytest_django


@pytest.fixture
def target_start_datetime():
    # Prochain Lundi à 10:00 (correspond aux schedules définis dans conftest)
    # Lundi = 0.
    now = datetime.now()
    days_ahead = 0 - now.weekday()
    if days_ahead <= 0:
        days_ahead += 7
    from datetime import timedelta
    next_monday = now.date() + timedelta(days=days_ahead)
    return make_aware(datetime.combine(next_monday, time(10, 0)))


@pytest.fixture
def appointment(db, client_profile, salon, salon_staff_1, service, target_start_datetime):
    from datetime import timedelta
    return Appointment.objects.create(
        client=client_profile,
        salon=salon,
        staff=salon_staff_1,
        service=service,
        start_time=target_start_datetime + timedelta(days=1), # Mardi
        end_time=target_start_datetime + timedelta(days=1, minutes=30),
        status=AppointmentStatus.CONFIRMED.value,
    )


@pytest.mark.django_db
class TestRescheduleAppointmentAPI:
    def test_reschedule_success(
        self, auth_client_customer, appointment, setup_schedules, target_start_datetime
    ):
        url = reverse("appointments-reschedule", kwargs={"pk": appointment.id})
        
        target_str = target_start_datetime.strftime("%Y-%m-%d %H:%M:%S")

        response = auth_client_customer.post(url, {"start_time": target_str})

        assert response.status_code == status.HTTP_200_OK
        
        appointment.refresh_from_db()
        assert appointment.start_time == target_start_datetime

    def test_reschedule_unavailable_slot(
        self, auth_client_customer, appointment, setup_schedules, target_start_datetime
    ):
        url = reverse("appointments-reschedule", kwargs={"pk": appointment.id})
        
        # Dimanche (jour = 6, salon fermé)
        from datetime import timedelta
        sunday = target_start_datetime + timedelta(days=6)
        target_str = sunday.strftime("%Y-%m-%d %H:%M:%S")

        response = auth_client_customer.post(url, {"start_time": target_str})

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "n'est pas disponible" in response.data["error"]["message"]
