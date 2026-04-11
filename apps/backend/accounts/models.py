from django.contrib.auth.models import UserManager
from django.db.models import BooleanField
from django.db.models import ImageField
from django.db.models import EmailField
from core.models import BaseModel
from django.contrib.auth.models import PermissionsMixin
from django.contrib.auth.base_user import AbstractBaseUser
from django.db import models
from django.db.models import CharField


class UserRole(models.TextChoices):
    CLIENT = "CLIENT", "Client"
    SALON_OWNER = "SALON_OWNER", "Propriétaire de Salon"
    BARBER = "BARBER", "Coiffeur/Employé"
    ADMIN = "ADMIN", "Administrateur"


class User(AbstractBaseUser, PermissionsMixin, BaseModel):
    """
    Custom user with authentification by phone number.
    A user can be both CLIENT and SALON_OWNER.
    """

    phone_number: CharField = models.CharField(max_length=20, unique=True, db_index=True)
    email: EmailField = models.EmailField(blank=True, null=True)
    first_name: CharField = models.CharField(max_length=100)
    last_name: CharField = models.CharField(max_length=100)
    role: CharField = models.CharField(
        max_length=20, choices=UserRole.choices, default=UserRole.CLIENT
    )
    avatar: ImageField = models.ImageField(upload_to="avatars/", blank=True, null=True)
    city: CharField = models.CharField(
        max_length=50, blank=True, default="Douala"
    )  # Ville par défaut
    country: CharField = models.CharField(max_length=50, blank=True, default="Cameroon")
    is_verified: BooleanField = models.BooleanField(default=False)  # Vérif OTP
    is_staff: BooleanField = models.BooleanField(default=False)
    fcm_token: CharField = models.CharField(
        max_length=255, blank=True, null=True
    )  # Push notifications

    USERNAME_FIELD = "phone_number"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    objects = UserManager()

    class Meta:
        db_table = "users"
        verbose_name = "Utilisateur"
