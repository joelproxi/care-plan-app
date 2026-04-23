import random
from datetime import timedelta

from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from rest_framework_simplejwt.tokens import RefreshToken

from core.enums import ErrorCode
from core.exceptions import AppAPIException

from .models import ClientProfile, OTPCode, ProfessionalProfile, User


def generate_and_send_otp(user: User) -> OTPCode:
    """
    Generates a 6-digit OTP code for the given user, invalidates previous active OTPs,
    saves the new code, and "sends" it (printed to console for local testing).
    """
    # Invalidate existing unused codes
    OTPCode.objects.filter(user=user, is_used=False).update(is_used=True)

    # Generate 6-digit code
    code = f"{random.randint(0, 999999):06d}"
    expires_at = timezone.now() + timedelta(minutes=5)

    otp = OTPCode.objects.create(user=user, code=code, expires_at=expires_at, is_used=False)

    # Mock sending SMS (visible in server logs locally)
    print("\n" + "=" * 50)
    print(f"SMS TO: {user.phone_number}")
    print(f"MESSAGE: Votre code de vérification est {code}")
    print("=" * 50 + "\n")

    return otp


def start_auth(phone_number: str, app_origin: str, **kwargs) -> dict:
    """
    Uber-style unified auth entry point.
    - If user doesn't exist → create user + profile + send OTP.
    - If user exists but missing profile for this app → create profile + send OTP.
    - If user exists and has profile → send OTP (login flow).
    """
    first_name = kwargs.get("first_name")
    last_name = kwargs.get("last_name")
    professional_type = kwargs.get("professional_type", "STAFF")

    try:
        user = User.objects.get(phone_number=phone_number)
        is_new_user = False
    except User.DoesNotExist:
        # New user: first_name and last_name are required
        if not first_name or not last_name:
            raise AppAPIException(
                ErrorCode.VALIDATION_ERROR,
                message=_("Le prénom et le nom sont requis pour la première inscription."),
            )

        user = User(phone_number=phone_number, first_name=first_name, last_name=last_name)
        user.is_verified = False
        user.set_unusable_password()
        user.save()
        is_new_user = True

    # Ensure the correct profile exists for the calling app
    if app_origin == "CLIENT_APP":
        ClientProfile.objects.get_or_create(user=user)
    elif app_origin == "STAFF_APP":
        ProfessionalProfile.objects.get_or_create(user=user, defaults={"type": professional_type})

    generate_and_send_otp(user)

    return {
        "phone_number": user.phone_number,
        "is_new_user": is_new_user,
    }


def verify_otp_and_generate_tokens(phone_number: str, code: str) -> dict:
    try:
        user = User.objects.get(phone_number=phone_number)
    except User.DoesNotExist:
        raise AppAPIException(ErrorCode.USER_NOT_FOUND)

    try:
        otp = OTPCode.objects.get(user=user, code=code, is_used=False)
    except OTPCode.DoesNotExist:
        raise AppAPIException(ErrorCode.INVALID_OTP)

    if otp.expires_at < timezone.now():
        raise AppAPIException(ErrorCode.EXPIRED_OTP)

    # Mark OTP as used
    otp.is_used = True
    otp.save()

    # Mark User as verified
    if not user.is_verified:
        user.is_verified = True
        user.save()

    refresh = RefreshToken.for_user(user)

    # Determine which profiles the user possesses
    active_roles = []
    if hasattr(user, "client_profile"):
        active_roles.append("CLIENT")
    if hasattr(user, "professional_profile"):
        active_roles.append(user.professional_profile.type)

    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
        "user": {
            "id": str(user.id),
            "phone_number": user.phone_number,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "roles": active_roles,
        },
    }
