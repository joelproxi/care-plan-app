import pytest

from core.enums import ErrorCode
from core.exceptions import AppAPIException
from salons.models import SalonStaff
from salons.services import add_staff_to_salon, create_salon


@pytest.mark.django_db
class TestSalonServices:
    @pytest.mark.parametrize(
        "profile_fixture, expected_error",
        [
            ("owner_profile", None),
            ("staff_profile", ErrorCode.PERMISSION_DENIED),
        ],
        ids=["success_salon_owner", "error_staff_permission"],
    )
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

    @pytest.mark.parametrize(
        "profile_fixture, already_exists, expected_error",
        [
            ("staff_profile", False, None),  # Ajout normal d'un Staff
            ("staff_profile", True, ErrorCode.VALIDATION_ERROR),  # Staff déjà présent
            ("owner_profile", False, ErrorCode.VALIDATION_ERROR),  # Type incorrect
        ],
        ids=["success_add", "error_already_exists", "error_wrong_type"],
    )
    def test_add_staff_to_salon_service(
        self, request, owner_profile, profile_fixture, already_exists, expected_error
    ):
        """Test l'ajout d'un membre à un salon avec la couche service."""
        salon = create_salon(owner=owner_profile, name="Salon Base", address="Test")
        profile = request.getfixturevalue(profile_fixture)

        # Setup initial state for already_exists
        if already_exists:
            SalonStaff.objects.create(salon=salon, staff=profile)

        if expected_error:
            with pytest.raises(AppAPIException) as excinfo:
                add_staff_to_salon(owner_profile, salon, profile)
            assert excinfo.value.code == expected_error
        else:
            staff_rel = add_staff_to_salon(owner_profile, salon, profile)
            assert staff_rel.id is not None
            assert staff_rel.staff == profile

    def test_add_staff_wrong_owner(self, owner_profile, staff_profile):
        """Un non-propriétaire ne peut pas ajouter de staff."""
        salon = create_salon(owner=owner_profile, name="Salon X", address="Test")
        # staff_profile essaie d'ajouter quelqu'un → il n'est pas owner
        with pytest.raises(AppAPIException) as excinfo:
            add_staff_to_salon(staff_profile, salon, staff_profile)
        assert excinfo.value.code == ErrorCode.PERMISSION_DENIED
