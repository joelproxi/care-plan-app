import pytest
from django.urls import reverse

from core.enums import SuccessMessage


@pytest.mark.django_db
class TestSalonAPI:

    def test_create_salon_success(self, auth_client_owner):
        """Un SALON_OWNER peut créer un salon."""
        url = reverse('salon-list-create')
        data = {
            "name": "Nouveau Salon Pro",
            "address": "123 Avenue des Champs"
        }
        response = auth_client_owner.post(url, data, format='json')
        
        assert response.status_code == 201
        assert response.data["success"] is True
        assert response.data["message"] == SuccessMessage.OPERATION_SUCCESSFUL.value
        assert response.data["data"]["name"] == "Nouveau Salon Pro"
        assert response.data["data"]["city"] == "Douala" # Valeur par défaut
        
    def test_create_salon_permission_denied(self, auth_client_staff):
        """Un profil STAFF ne peut pas créer de salon (HTTP 403 / ou erreur Permission)."""
        url = reverse('salon-list-create')
        data = {
            "name": "Tentative Staff",
            "address": "123 Rue de la Fraude"
        }
        response = auth_client_staff.post(url, data, format='json')
        
        # Le service renvoie PERMISSION_DENIED. Vérifions qu'on a bien une erreur custom.
        assert response.status_code == 403
        assert response.data["success"] is False

    @pytest.mark.parametrize("client_fixture", [
        "auth_client_owner",
        "auth_client_staff",
    ], ids=["read_as_owner", "read_as_staff"])
    def test_list_salons(self, request, client_fixture, salon):
        """La liste des salons est accessible aux utilisateurs authentifiés."""
        client = request.getfixturevalue(client_fixture)
        url = reverse('salon-list-create')
        
        response = client.get(url)
        assert response.status_code == 200
        assert response.data["success"] is True
        # On a paginé, la liste est dans "results" de la pagination standard The response format?
        # Notre CustomPagination wrapper structure les données avec "results" et "pagination"
        assert "results" in response.data["data"]
        assert "pagination" in response.data["data"]

    def test_get_salon_detail_success(self, auth_client_owner, salon):
        """Un utilisateur peut voir les détails d'un salon précis."""
        url = reverse('salon-detail', kwargs={"pk": salon.id})
        response = auth_client_owner.get(url)
        
        assert response.status_code == 200
        assert response.data["success"] is True
        assert response.data["data"]["name"] == salon.name
        
    def test_get_salon_detail_not_found(self, auth_client_owner):
        """Erreur 404 si le salon n'existe pas."""
        import uuid
        url = reverse('salon-detail', kwargs={"pk": uuid.uuid4()})
        response = auth_client_owner.get(url)
        
        assert response.status_code == 404
        assert response.data["success"] is False
