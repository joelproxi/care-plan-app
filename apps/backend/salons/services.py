from decimal import Decimal
from typing import Optional

from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils.translation import gettext_lazy as _
from rest_framework import status

from accounts.models import ProfessionalProfile, ProfessionalType
from core.enums import ErrorCode
from core.exceptions import AppAPIException

from .models import Salon, SalonPhoto, SalonStaff


def create_salon(
    owner: ProfessionalProfile,
    name: str,
    address: str,
    description: str = "",
    city: str = "Douala",
    latitude: Optional[Decimal] = None,
    longitude: Optional[Decimal] = None,
) -> Salon:
    """
    Créer un nouveau salon et l'associer au profil ProfessionalProfile (qui doit être SALON_OWNER).
    """
    if owner.type != ProfessionalType.SALON_OWNER:
        raise AppAPIException(
            ErrorCode.PERMISSION_DENIED,
            message=_("Vous devez être un propriétaire de salon pour effectuer cette action."),
            status_code=status.HTTP_403_FORBIDDEN,
        )

    try:
        salon = Salon.objects.create(
            name=name,
            owner=owner,
            description=description,
            address=address,
            city=city,
            latitude=latitude,
            longitude=longitude,
            is_active=True,
        )
    except DjangoValidationError as e:
        # En cas d'erreur levée par model.clean() ou autre.
        raise AppAPIException(ErrorCode.VALIDATION_ERROR, message=str(e))

    return salon


def add_staff_to_salon(
    owner: ProfessionalProfile, salon: Salon, staff: ProfessionalProfile
) -> SalonStaff:
    """
    Associe un employé à un salon. L'employé doit être de type STAFF.
    Seul le propriétaire du salon peut effectuer cette action.
    """
    if salon.owner != owner:
        raise AppAPIException(
            ErrorCode.PERMISSION_DENIED,
            message=_("Vous n'êtes pas le gérant de ce salon."),
            status_code=status.HTTP_403_FORBIDDEN,
        )

    if staff.type != ProfessionalType.STAFF:
        raise AppAPIException(
            ErrorCode.VALIDATION_ERROR,
            message=_("Le profil doit être de type STAFF."),
        )

    if SalonStaff.objects.filter(salon=salon, staff=staff).exists():
        raise AppAPIException(
            ErrorCode.VALIDATION_ERROR,
            message=_("Cet employé est déjà rattaché à ce salon."),
        )

    return SalonStaff.objects.create(salon=salon, staff=staff)


def add_photo_to_salon(
    owner: ProfessionalProfile, salon: Salon, image_file, is_cover: bool = False
) -> SalonPhoto:
    """
    Ajoute une photo au portfolio du salon.
    Seul le propriétaire du salon peut effectuer cette action.
    """
    if salon.owner != owner:
        raise AppAPIException(
            ErrorCode.PERMISSION_DENIED,
            message=_("Vous n'êtes pas le gérant de ce salon."),
            status_code=status.HTTP_403_FORBIDDEN,
        )

    return SalonPhoto.objects.create(salon=salon, image=image_file, is_cover=is_cover)
