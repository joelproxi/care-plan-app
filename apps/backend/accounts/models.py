from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import PermissionsMixin, UserManager
from django.db import models
from django.db.models import (
    BooleanField,
    CharField,
    DateTimeField,
    EmailField,
    ForeignKey,
    ImageField,
    OneToOneField,
)

from core.models import BaseModel


class User(AbstractBaseUser, PermissionsMixin, BaseModel):
    """
    Custom user with authentication by phone number.
    A single phone number = a single identity.
    Profiles (ClientProfile, ProfessionalProfile) determine what the user can do.
    """

    phone_number: CharField = models.CharField(max_length=20)
    email: EmailField = models.EmailField(blank=True, null=True)
    first_name: CharField = models.CharField(max_length=100)
    last_name: CharField = models.CharField(max_length=100)

    avatar: ImageField = models.ImageField(upload_to="avatars/", blank=True, null=True)
    city: CharField = models.CharField(max_length=50, blank=True, default="Douala")
    country: CharField = models.CharField(max_length=50, blank=True, default="Cameroon")
    is_verified: BooleanField = models.BooleanField(default=False)
    is_staff: BooleanField = models.BooleanField(default=False)
    fcm_token: CharField = models.CharField(max_length=255, blank=True, null=True)

    USERNAME_FIELD = "phone_number"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    objects = UserManager()

    class Meta:
        db_table = "users"
        verbose_name = "Utilisateur"
        constraints = [
            models.UniqueConstraint(fields=["phone_number"], name="unique_user_phone_number")
        ]
        indexes = [models.Index(fields=["phone_number"], name="idx_user_phone_number")]


class OTPCode(BaseModel):
    """OTP codes for phone number verification."""

    user: ForeignKey = models.ForeignKey(User, on_delete=models.CASCADE, related_name="otp_codes")
    code: CharField = models.CharField(max_length=6)
    expires_at: DateTimeField = models.DateTimeField()
    is_used: BooleanField = models.BooleanField(default=False)

    class Meta:
        db_table = "otp_codes"
        indexes = [
            models.Index(fields=["code"], name="idx_otp_code"),
            models.Index(fields=["expires_at"], name="idx_otp_expires_at"),
        ]


class ClientProfile(BaseModel):
    """Profile for users of the Client app (booking haircuts, etc.)."""

    user: models.OneToOneField = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="client_profile"
    )

    class Meta:
        db_table = "client_profiles"
        verbose_name = "Profil Client"


class ProfessionalType(models.TextChoices):
    STAFF = "STAFF", "Employé/Coiffeur"
    SALON_OWNER = "SALON_OWNER", "Propriétaire de Salon"


class ProfessionalProfile(BaseModel):
    """Profile for users of the Pro app (manage salon, work as staff, etc.)."""

    user: OneToOneField = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="professional_profile"
    )
    type: CharField = models.CharField(
        max_length=20, choices=ProfessionalType.choices, default=ProfessionalType.STAFF
    )
    is_active: BooleanField = models.BooleanField(default=True)

    class Meta:
        db_table = "professional_profiles"
        verbose_name = "Profil Professionnel"
