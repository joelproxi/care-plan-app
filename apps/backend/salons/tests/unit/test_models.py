import pytest
from django.core.exceptions import ValidationError

from accounts.models import ProfessionalProfile, ProfessionalType, User
from salons.models import Salon, SalonPhoto, SalonStaff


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
class TestSalonModel:

    def test_create_salon_with_valid_owner(self, salon):
        """Un salon créé avec un owner de type SALON_OWNER doit réussir."""
        assert salon.id is not None
        assert salon.name == "Beauty Salon"

    def test_create_salon_with_invalid_owner(self, staff_profile):
        """Un salon ayant pour owner un profil STAFF doit lever une ValidationError."""
        salon = Salon(
            name="Invalid Salon",
            owner=staff_profile,
            address="123 Rue de la Paix"
        )
        with pytest.raises(ValidationError) as excinfo:
            salon.save()
        assert "owner" in excinfo.value.message_dict


@pytest.mark.django_db
class TestSalonStaffModel:

    def test_create_salon_staff_valid(self, salon, staff_profile):
        """Un profil STAFF peut être ajouté à un salon."""
        staff = SalonStaff.objects.create(salon=salon, staff=staff_profile)
        assert staff.id is not None
        assert staff.is_active is True

    def test_create_salon_staff_invalid(self, salon, owner_profile):
        """Un profil SALON_OWNER ajouté comme staff doit lever une ValidationError."""
        staff = SalonStaff(salon=salon, staff=owner_profile)
        with pytest.raises(ValidationError) as excinfo:
            staff.save()
        assert "staff" in excinfo.value.message_dict


@pytest.mark.django_db
class TestSalonPhotoModel:

    def test_only_one_cover_photo(self, salon):
        """Si on met une photo en cover, l'ancienne cover doit être désactivée."""
        # Note: In actual project, images files need to be mocked or handled. 
        # Here we just test logic.
        photo1 = SalonPhoto.objects.create(salon=salon, image="test1.jpg", is_cover=True)
        assert photo1.is_cover is True

        photo2 = SalonPhoto.objects.create(salon=salon, image="test2.jpg", is_cover=True)
        
        photo1.refresh_from_db()
        assert photo1.is_cover is False
        assert photo2.is_cover is True
