import pytest
from django.core.exceptions import ValidationError
from accounts.models import User, ProfessionalProfile, ProfessionalType
from salons.models import Salon, SalonStaff, SalonPhoto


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


@pytest.mark.django_db
class TestSalonModelValidations:

    @pytest.mark.parametrize("profile_fixture, should_raise", [
        ("owner_profile", False),  # SALON_OWNER: OK
        ("staff_profile", True),   # STAFF: Erreur
    ], ids=["valid_owner", "invalid_owner"])
    def test_salon_owner_type_constraint(self, request, profile_fixture, should_raise):
        """Vérifie qu'on ne peut assigner qu'un profil SALON_OWNER à un Salon."""
        profile = request.getfixturevalue(profile_fixture)
        salon = Salon(name="Test Salon", owner=profile, address="Adress")
        
        if should_raise:
            with pytest.raises(ValidationError) as excinfo:
                salon.save()
            assert "owner" in excinfo.value.message_dict
        else:
            salon.save()
            assert salon.id is not None


@pytest.mark.django_db
class TestSalonStaffValidations:

    @pytest.mark.parametrize("profile_fixture, should_raise", [
        ("staff_profile", False),  # STAFF: OK
        ("owner_profile", True),   # SALON_OWNER: Erreur
    ], ids=["valid_staff", "invalid_staff"])
    def test_salon_staff_type_constraint(self, salon, request, profile_fixture, should_raise):
        """Vérifie qu'un ajout au staff n'accepte que des profils de type STAFF."""
        profile = request.getfixturevalue(profile_fixture)
        staff_rel = SalonStaff(salon=salon, staff=profile)
        
        if should_raise:
            with pytest.raises(ValidationError) as excinfo:
                staff_rel.save()
            assert "staff" in excinfo.value.message_dict
        else:
            staff_rel.save()
            assert staff_rel.id is not None


@pytest.mark.django_db
class TestSalonPhotoValidations:

    @pytest.mark.parametrize("first_is_cover, second_is_cover, expected_first_state", [
        (True, True, False),   # La 2e devient cover → la 1ere perd le statut
        (True, False, True),   # La 2e n'est pas cover → la 1ere garde le statut
        (False, True, False),  # La 1ere n'était pas cover
    ], ids=["switch_cover", "keep_cover", "new_cover"])
    def test_cover_photo_exclusivity(self, salon, first_is_cover, second_is_cover, expected_first_state):
        """Test la logique de remplacement exclusif de la photo de couverture."""
        photo1 = SalonPhoto.objects.create(salon=salon, image="test1.jpg", is_cover=first_is_cover)
        photo2 = SalonPhoto.objects.create(salon=salon, image="test2.jpg", is_cover=second_is_cover)
        
        photo1.refresh_from_db()
        assert photo1.is_cover is expected_first_state
        assert photo2.is_cover is second_is_cover
