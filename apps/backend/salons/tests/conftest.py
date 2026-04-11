import pytest
from accounts.models import User, ProfessionalProfile, ProfessionalType
from salons.models import Salon

@pytest.fixture
def owner_profile(db):
    user = User.objects.create(phone_number="+237600000001", first_name="Owner", last_name="Test")
    return ProfessionalProfile.objects.create(user=user, type=ProfessionalType.SALON_OWNER)

@pytest.fixture
def staff_profile(db):
    user = User.objects.create(phone_number="+237600000002", first_name="Staff", last_name="Test")
    return ProfessionalProfile.objects.create(user=user, type=ProfessionalType.STAFF)

@pytest.fixture
def salon(db, owner_profile):
    return Salon.objects.create(
        name="Beauty Salon",
        owner=owner_profile,
        address="123 Rue de Paris"
    )
