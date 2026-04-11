from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import (
    BooleanField,
    CharField,
    DecimalField,
    ForeignKey,
    PositiveIntegerField,
    TextField,
)

from core.models import BaseModel
from salons.models import Salon


class ServiceCategory(BaseModel):
    """
    Catégories globales pour unifier les prestations.
    ex: Coiffure Homme, Coiffure Femme, Soins du Visage, Tresses...
    """
    name: CharField = models.CharField(
        max_length=150, unique=True, verbose_name="Nom de la catégorie"
    )
    description: TextField = models.TextField(blank=True, verbose_name="Description globale")
    is_active: BooleanField = models.BooleanField(default=True, verbose_name="Actif")
    
    class Meta:
        db_table = "service_categories"
        verbose_name = "Catégorie de Service"
        verbose_name_plural = "Catégories de Services"

    def __str__(self):
        return self.name


class Service(BaseModel):
    """
    Prestation proposée par un salon spécifique.
    """
    salon: ForeignKey = models.ForeignKey(
        Salon, on_delete=models.CASCADE, related_name="services"
    )
    category: ForeignKey = models.ForeignKey(
        ServiceCategory, on_delete=models.RESTRICT, related_name="services"
    )
    name: CharField = models.CharField(max_length=200, verbose_name="Nom de la prestation")
    description: CharField = models.TextField(blank=True, verbose_name="Détails de la prestation")
    
    price: DecimalField = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name="Prix (FCFA)"
    )
    
    # Très important pour caluler la disponibilité dans l'agenda
    duration_in_minutes: PositiveIntegerField = models.PositiveIntegerField(
        default=30, verbose_name="Durée estimée (minutes)"
    )
    
    is_active: BooleanField = models.BooleanField(default=True, verbose_name="Disponible")

    class Meta:
        db_table = "services"
        verbose_name = "Prestation"
        verbose_name_plural = "Prestations"
        unique_together = ("salon", "name")

    def __str__(self):
        return f"{self.name} - {self.salon.name}"
