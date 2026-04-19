from decimal import Decimal

import pytest

from core.enums import ErrorCode
from core.exceptions import AppAPIException
from services.services import create_salon_service


@pytest.mark.django_db
class TestCreationSalonService:
    @pytest.mark.parametrize(
        "profile_fixture, expected_error",
        [
            ("owner_profile", None),  # Succès : L'owner peut créer un service
            ("staff_profile", ErrorCode.PERMISSION_DENIED),  # Le staff ne peut pas
        ],
        ids=["success_salon_owner", "error_staff_permission"],
    )
    def test_create_salon_service_permission(
        self, request, salon, category, profile_fixture, expected_error
    ):
        """Vérifie la sécurité de la création de la prestation."""
        profile = request.getfixturevalue(profile_fixture)

        # Le staff_profile n'est pas l'owner du salon créé dans la fixture (salon)
        if expected_error:
            with pytest.raises(AppAPIException) as excinfo:
                create_salon_service(
                    owner=profile,
                    salon=salon,
                    category_id=str(category.id),
                    name="Test Prestation",
                    price=Decimal("5000"),
                )
            assert excinfo.value.code == expected_error
        else:
            service = create_salon_service(
                owner=profile,
                salon=salon,
                category_id=str(category.id),
                name="Test Prestation",
                price=Decimal("5000"),
            )
            assert service.id is not None
            assert service.name == "Test Prestation"

    def test_create_service_duplicate_name_fails(self, owner_profile, salon, category):
        """
        Vérifie qu'un salon ne peut pas créer deux prestations avec le même nom (unique).
        """
        create_salon_service(owner_profile, salon, str(category.id), "Unique Name", Decimal("100"))

        with pytest.raises(AppAPIException) as excinfo:
            create_salon_service(
                owner_profile, salon, str(category.id), "Unique Name", Decimal("200")
            )

        assert excinfo.value.code == ErrorCode.VALIDATION_ERROR
