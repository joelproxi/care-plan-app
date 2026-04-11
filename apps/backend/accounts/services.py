import random
from datetime import timedelta
from django.utils import timezone
from rest_framework_simplejwt.tokens import RefreshToken

from core.enums import ErrorCode
from core.exceptions import AppAPIException
from .models import OTPCode, User


def generate_and_send_otp(user: User) -> OTPCode:
    """
    Generates a 6-digit OTP code for the given user, invalidates previous active OTPs,
    saves the new code, and "sends" it (printed to console for local testing).
    """
    # Invalidate existing unused codes
    OTPCode.objects.filter(user=user, is_used=False).update(is_used=True)

    # Generate 6-digit code
    code = f"{random.randint(0, 999999):06d}"
    expires_at = timezone.now() + timedelta(minutes=5)  # OTP valid for 5 minutes

    otp = OTPCode.objects.create(
        user=user, code=code, expires_at=expires_at, is_used=False
    )

    # Mock sending SMS (visible in server logs locally)
    print(f"\n" + "=" * 50)
    print(f"SMS TO: {user.phone_number}")
    print(f"MESSAGE: Votre code de vérification est {code}")
    print(f"=" * 50 + "\n")

    return otp


def create_user_and_send_otp(validated_data: dict) -> User:
    phone_number = validated_data.get("phone_number")
    if User.objects.filter(phone_number=phone_number).exists():
        raise AppAPIException(ErrorCode.PHONE_ALREADY_EXISTS)

    user = User(**validated_data)
    user.is_verified = False
    user.set_unusable_password()
    user.save()

    generate_and_send_otp(user)
    return user


def process_otp_request(phone_number: str) -> None:
    try:
        user = User.objects.get(phone_number=phone_number)
    except User.DoesNotExist:
        raise AppAPIException(ErrorCode.USER_NOT_FOUND)

    generate_and_send_otp(user)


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
    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
        "user": {
            "id": str(user.id),
            "phone_number": user.phone_number,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "role": user.role,
        },
    }
