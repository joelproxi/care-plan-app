import random
from datetime import timedelta
from django.utils import timezone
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
    expires_at = timezone.now() + timedelta(minutes=5)   # OTP valid for 5 minutes
    
    otp = OTPCode.objects.create(
        user=user,
        code=code,
        expires_at=expires_at,
        is_used=False
    )
    
    # Mock sending SMS (visible in server logs locally)
    print(f"\n" + "="*50)
    print(f"SMS TO: {user.phone_number}")
    print(f"MESSAGE: Votre code de vérification est {code}")
    print(f"="*50 + "\n")
    
    return otp
