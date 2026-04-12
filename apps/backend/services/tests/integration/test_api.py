import pytest
from django.urls import reverse

from services.models import Service


@pytest.mark.django_db
class TestServiceAPI:

    def test_list_categories_public(self, auth_client_staff, category):
        """La récupération des catégories est accessible."""
        url = reverse('service-category-list')
        response = auth_client_staff.get(url)
        
        assert response.status_code == 200
        assert response.data["success"] is True
        assert len(response.data["data"]) >= 1

    def test_create_service_success(self, auth_client_owner, salon, category):
        """Le gérant peut ajouter un service à son salon."""
        url = reverse('service-list-create')
        data = {
            "salon_id": str(salon.id),
            "category_id": str(category.id),
            "name": "Nouveau Soin Visage",
            "price": "15000",
            "duration_in_minutes": 45
        }
        
        response = auth_client_owner.post(url, data, format='json')
        assert response.status_code == 201
        assert response.data["success"] is True
        
        service_id = response.data["data"]["id"]
        assert Service.objects.filter(id=service_id).exists()

    def test_create_service_permission_denied(self, auth_client_staff, salon, category):
        """Le staff ne peut pas créer de prestation (403 Custom Error)."""
        url = reverse('service-list-create')
        data = {
            "salon_id": str(salon.id),
            "category_id": str(category.id),
            "name": "Tentative de Fraude",
            "price": "5000",
            "duration_in_minutes": 30
        }
        
        response = auth_client_staff.post(url, data, format='json')
        assert response.status_code == 403
        assert response.data["success"] is False

    @pytest.mark.parametrize("client_fixture", [
        "auth_client_owner",
        "auth_client_staff",
    ], ids=["read_owner", "read_staff"])
    def test_list_services(self, request, client_fixture, owner_profile, salon, category):
        """Tout le monde peut lister les services du salon."""
        # On s'assure qu'un service existe
        from decimal import Decimal

        from services.services import create_salon_service
        create_salon_service(owner_profile, salon, str(category.id), "Service 1", Decimal('1000'))
        
        client = request.getfixturevalue(client_fixture)
        url = reverse('service-list-create') + f"?salon_id={salon.id}"
        
        response = client.get(url)
        assert response.status_code == 200
        assert response.data["success"] is True
        assert "results" in response.data["data"]
        assert "pagination" in response.data["data"]
        assert len(response.data["data"]["results"]) >= 1
