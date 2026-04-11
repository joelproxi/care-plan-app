import pytest
from django.urls import reverse


@pytest.mark.django_db
class TestBookingsAPI:
    def test_get_available_slots_api(self, auth_client_customer, salon, service, setup_schedules):
        """Le client liste les créneaux avec succès via GET params."""
        url = reverse("available-slots")
        params = {"salon_id": str(salon.id), "service_id": str(service.id), "date": "2026-01-05"}

        response = auth_client_customer.get(url, params)
        assert response.status_code == 200
        assert response.data["success"] is True

        data = response.data["data"]
        assert len(data) > 0
        assert "time" in data[0]

    def test_create_appointment_api(self, auth_client_customer, salon, service, setup_schedules):
        """Le client réserve ce créneau."""
        url = reverse("appointments-create")
        data = {
            "salon_id": str(salon.id),
            "service_id": str(service.id),
            "start_time": "2026-01-05 10:00:00",
            "notes": "Premium haircut",
        }

        response = auth_client_customer.post(url, data, format="json")
        assert response.status_code == 201
        assert response.data["success"] is True
        assert response.data["data"]["status"] == "CONFIRMED"
