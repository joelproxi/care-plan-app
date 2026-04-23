from decimal import Decimal

from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError
from django.utils.translation import gettext_lazy as _

from accounts.models import ProfessionalProfile, ProfessionalType
from core.enums import ErrorCode
from core.exceptions import AppAPIException
from salons.models import Salon

from .models import Service, ServiceCategory


def create_salon_service(
    owner: ProfessionalProfile,
    salon: Salon,
    category_id: str,
    name: str,
    price: Decimal,
    duration_in_minutes: int = 30,
    description: str = "",
) -> Service:
    """
    Crée une prestation pour un salon.
    Contrôle : Seul le propriétaire du salon (SALON_OWNER) peut ajouter un service.
    """
    if owner.type != ProfessionalType.SALON_OWNER:
        raise AppAPIException(
            ErrorCode.PERMISSION_DENIED,
            message=_("Seuls les gérants peuvent ajouter des prestations au salon."),
            status_code=403,
        )

    if salon.owner != owner:
        raise AppAPIException(
            ErrorCode.PERMISSION_DENIED,
            message=_("Vous n'êtes pas le gérant de ce salon."),
            status_code=403,
        )

    try:
        category = ServiceCategory.objects.get(id=category_id, is_active=True)
    except ServiceCategory.DoesNotExist:
        raise AppAPIException(
            ErrorCode.NOT_FOUND, message=_("Cette catégorie n'existe pas ou est inactive.")
        )

    try:
        service = Service.objects.create(
            salon=salon,
            category=category,
            name=name,
            description=description,
            price=price,
            duration_in_minutes=duration_in_minutes,
            is_active=True,
        )
    except IntegrityError:
        raise AppAPIException(
            ErrorCode.VALIDATION_ERROR,
            message=_("Une prestation avec ce nom existe déjà pour ce salon."),
        )
    except DjangoValidationError as e:
        raise AppAPIException(ErrorCode.VALIDATION_ERROR, message=str(e.message_dict))

    return service
