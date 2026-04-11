import pytest
from rest_framework.test import APIClient

from accounts.models import ProfessionalProfile, ProfessionalType, User
from salons.models import Salon
from services.models import ServiceCategory


@pytest.fixture
def owner_profile(db):
    user = User.objects.create(
        phone_number="+237700000001", first_name="ServOwner", last_name="Test"
    )
    return ProfessionalProfile.objects.create(user=user, type=ProfessionalType.SALON_OWNER)

@pytest.fixture
def staff_profile(db):
    user = User.objects.create(
        phone_number="+237700000002", first_name="ServStaff", last_name="Test"
    )
    return ProfessionalProfile.objects.create(user=user, type=ProfessionalType.STAFF)

@pytest.fixture
def salon(db, owner_profile):
    return Salon.objects.create(
        name="Catalogue Salon",
        owner=owner_profile,
        address="123 Rue de Douala"
    )

@pytest.fixture
def category(db):
    return ServiceCategory.objects.create(name="Coupe Homme", is_active=True)

@pytest.fixture
def auth_client_owner(owner_profile):
    client = APIClient()
    client.credentials(HTTP_X_API_KEY="care-plan-secret-key-2026", HTTP_X_APP_ORIGIN="STAFF_APP")
    client.force_authenticate(user=owner_profile.user)
    return client

@pytest.fixture
def auth_client_staff(staff_profile):
    client = APIClient()
    client.credentials(HTTP_X_API_KEY="care-plan-secret-key-2026", HTTP_X_APP_ORIGIN="STAFF_APP")
    client.force_authenticate(user=staff_profile.user)
    return client
