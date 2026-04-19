import pytest
from django.urls import reverse
from django.utils.timezone import now, timedelta
from rest_framework import status
from rest_framework.test import APIClient

from bookings.enums import AppointmentStatus
from bookings.models import Appointment


@pytest.fixture
def appointment(db, client_profile, salon, salon_staff_1, service):
    return Appointment.objects.create(
        client=client_profile,
        salon=salon,
        staff=salon_staff_1,
        service=service,
        start_time=now() + timedelta(days=1),
        end_time=now() + timedelta(days=1, minutes=30),
        status=AppointmentStatus.CONFIRMED.value,
    )


@pytest.mark.django_db
class TestCancelAppointmentAPI:
    def test_cancel_appointment_by_client_success(self, auth_client_customer, appointment):
        url = reverse("appointments-cancel", kwargs={"pk": appointment.id})
        response = auth_client_customer.post(url, {"reason": "Malade"})

        assert response.status_code == status.HTTP_200_OK
        assert response.data["data"]["status"] == AppointmentStatus.CANCELLED.value

        appointment.refresh_from_db()
        assert appointment.status == AppointmentStatus.CANCELLED.value
        assert "Malade" in appointment.notes

    def test_cancel_appointment_unauthorized_user(self, client_profile, appointment): # type: ignore[unresolved-attribute]
        # Another client trying to cancel
        from accounts.models import ClientProfile, User

        other_user = User.objects.create(phone_number="+237000000000", first_name="Other")
        ClientProfile.objects.create(user=other_user)

        client = APIClient()
        client.credentials(HTTP_X_API_KEY="care-plan-secret-key-2026", HTTP_X_APP_ORIGIN="CLIENT_APP")
        client.force_authenticate(user=other_user)

        url = reverse("appointments-cancel", kwargs={"pk": appointment.id})
        response = client.post(url, {})

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_cancel_already_cancelled_appointment(self, auth_client_customer, appointment): # type: ignore[unresolved-attribute]
        appointment.status = AppointmentStatus.CANCELLED.value
        appointment.save()

        url = reverse("appointments-cancel", kwargs={"pk": appointment.id})
        response = auth_client_customer.post(url, {})

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "statut actuel" in response.data["error"]["message"]
