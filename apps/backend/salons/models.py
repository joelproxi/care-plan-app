from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import (
    BooleanField,
    CharField,
    DateTimeField,
    DecimalField,
    ForeignKey,
    ImageField,
    TextField,
)

from accounts.models import ProfessionalProfile, ProfessionalType
from core.models import BaseModel


class Salon(BaseModel):
    name: CharField = models.CharField(max_length=150, verbose_name="Nom du Salon")
    description: TextField = models.TextField(blank=True, verbose_name="Description")
    owner: ForeignKey = models.ForeignKey(
        ProfessionalProfile, 
        on_delete=models.CASCADE, 
        related_name="owned_salons",
        verbose_name="Gérant"
    )
    
    # Adresse et localisation géographique
    address: CharField = models.CharField(max_length=255, verbose_name="Adresse complète")
    city: CharField = models.CharField(max_length=50, default="Douala", verbose_name="Ville")
    latitude: DecimalField = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True, verbose_name="Latitude"
    )
    longitude: DecimalField = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True, verbose_name="Longitude"
    )
    
    is_active = models.BooleanField(default=True, verbose_name="Actif")

    class Meta:
        db_table = "salons"
        verbose_name = "Salon"
        verbose_name_plural = "Salons"

    def __str__(self):
        return f"{self.name} ({self.city})"

    def clean(self):
        if self.owner_id and self.owner.type != ProfessionalType.SALON_OWNER:
            raise ValidationError(
                {"owner": "Le gérant doit être un profil de type SALON_OWNER."}
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)


class SalonStaff(BaseModel):
    """
    Association entre un Employé (STAFF) et un Salon.
    Un employé peut travailler dans plusieurs salons.
    """
    salon: ForeignKey = models.ForeignKey(
        Salon, on_delete=models.CASCADE, related_name="staff_members"
    )
    staff: ForeignKey = models.ForeignKey(
        ProfessionalProfile, on_delete=models.CASCADE, related_name="employments"
    )
    
    is_active: BooleanField = models.BooleanField(default=True, verbose_name="Employé actif")
    joined_at: DateTimeField = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "salon_staff"
        verbose_name = "Membre du Staff"
        verbose_name_plural = "Membres du Staff"
        unique_together = ("salon", "staff")

    def clean(self):
        if self.staff_id and self.staff.type != ProfessionalType.STAFF:
            raise ValidationError(
                {"staff": "Le profil sélectionné doit être de type STAFF."}
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)


class SalonPhoto(BaseModel):
    salon: ForeignKey = models.ForeignKey(
        Salon, on_delete=models.CASCADE, related_name="photos"
    )
    image: ImageField = models.ImageField(upload_to="salons/photos/", verbose_name="Photo")
    is_cover: BooleanField = models.BooleanField(default=False, verbose_name="Photo de couverture")

    class Meta:
        db_table = "salon_photos"
        verbose_name = "Photo du Salon"
        verbose_name_plural = "Photos du Salon"

    def save(self, *args, **kwargs):
        # Si cette photo est définie comme couverture, on retire ce statut aux autres.
        if self.is_cover:
            SalonPhoto.objects.filter(salon=self.salon, is_cover=True).update(is_cover=False)
        super().save(*args, **kwargs)
