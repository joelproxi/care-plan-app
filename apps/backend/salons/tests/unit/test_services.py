import pytest

from accounts.models import ProfessionalProfile, ProfessionalType, User
from core.enums import ErrorCode
from core.exceptions import AppAPIException
from salons.services import add_staff_to_salon, create_salon


@pytest.fixture
def owner_profile(db):
    user = User.objects.create(phone_number="+237600000001", first_name="Owner", last_name="Test")
    return ProfessionalProfile.objects.create(user=user, type=ProfessionalType.SALON_OWNER)


@pytest.fixture
def staff_profile(db):
    user = User.objects.create(phone_number="+237600000002", first_name="Staff", last_name="Test")
    return ProfessionalProfile.objects.create(user=user, type=ProfessionalType.STAFF)


@pytest.mark.django_db
class TestSalonServices:

    def test_create_salon_service_success(self, owner_profile):
        """Le service crée correctement le salon si l'owner est SALON_OWNER."""
        salon = create_salon(
            owner=owner_profile, 
            name="Service Salon", 
            address="123 rue de Paris"
        )
        assert salon.id is not None
        assert salon.name == "Service Salon"
        assert salon.owner == owner_profile

    def test_create_salon_service_permission_denied(self, staff_profile):
        """Un profil STAFF ne peut pas créer un salon, l'API renvoie PERMISSION_DENIED."""
        with pytest.raises(AppAPIException) as excinfo:
            create_salon(
                owner=staff_profile, 
                name="Staff Salon", 
                address="123 rue de Paris"
            )
        assert excinfo.value.code == ErrorCode.PERMISSION_DENIED

    def test_add_staff_to_salon_success(self, owner_profile, staff_profile):
        """Associe correctement un STAFF à un Salon existant."""
        salon = create_salon(owner=owner_profile, name="Test", address="Test")
        staff_rel = add_staff_to_salon(salon, staff_profile)
        
        assert staff_rel.id is not None
        assert staff_rel.staff == staff_profile

    def test_add_staff_already_in_salon(self, owner_profile, staff_profile):
        """Bloque l'ajout si le STAFF est déjà présent dans le Salon."""
        salon = create_salon(owner=owner_profile, name="Test", address="Test")
        add_staff_to_salon(salon, staff_profile)
        
        with pytest.raises(AppAPIException) as excinfo:
            add_staff_to_salon(salon, staff_profile)
            
        assert excinfo.value.code == ErrorCode.VALIDATION_ERROR
        assert "déjà rattaché" in excinfo.value.message
