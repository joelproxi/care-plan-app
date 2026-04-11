import pytest
from core.exceptions import AppAPIException
from core.enums import ErrorCode
from accounts.models import User, ProfessionalProfile, ProfessionalType
from salons.models import Salon, SalonStaff
from salons.services import create_salon, add_staff_to_salon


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

    @pytest.mark.parametrize("profile_fixture, expected_error", [
        ("owner_profile", None),
        ("staff_profile", ErrorCode.PERMISSION_DENIED),
    ], ids=["success_salon_owner", "error_staff_permission"])
    def test_create_salon_service(self, request, profile_fixture, expected_error):
        """Test la logique de création d'un salon via la couche Service."""
        profile = request.getfixturevalue(profile_fixture)
        
        if expected_error:
            with pytest.raises(AppAPIException) as excinfo:
                create_salon(owner=profile, name="Test", address="123 rue")
            assert excinfo.value.code == expected_error
        else:
            salon = create_salon(owner=profile, name="Test", address="123 rue")
            assert salon.id is not None
            assert salon.owner == profile


    @pytest.mark.parametrize("profile_fixture, already_exists, expected_error", [
        ("staff_profile", False, None),  # Ajout normal d'un Staff
        ("staff_profile", True, ErrorCode.VALIDATION_ERROR), # Staff déjà présent
        ("owner_profile", False, ErrorCode.VALIDATION_ERROR), # Type incorrect
    ], ids=["success_add", "error_already_exists", "error_wrong_type"])
    def test_add_staff_to_salon_service(self, request, owner_profile, profile_fixture, already_exists, expected_error):
        """Test l'ajout d'un membre à un salon avec la couche service."""
        salon = create_salon(owner=owner_profile, name="Salon Base", address="Test")
        profile = request.getfixturevalue(profile_fixture)
        
        # Setup initial state for already_exists
        if already_exists:
            SalonStaff.objects.create(salon=salon, staff=profile)
            
        if expected_error:
            with pytest.raises(AppAPIException) as excinfo:
                add_staff_to_salon(salon, profile)
            assert excinfo.value.code == expected_error
        else:
            staff_rel = add_staff_to_salon(salon, profile)
            assert staff_rel.id is not None
            assert staff_rel.staff == profile
