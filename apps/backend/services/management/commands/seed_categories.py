from django.core.management.base import BaseCommand
from services.models import ServiceCategory


class Command(BaseCommand):
    help = "Seed the database with initial Service Categories"

    def handle(self, *args, **kwargs):
        categories = [
            {
                "name": "Coiffure Femme Africaine",
                "description": "Tresses, rajouts, tissages, lissages et soins complets.",
            },
            {
                "name": "Coiffure Homme & Barbier",
                "description": "Coupes pour hommes sélectives, entretien de barbe et rasage.",
            },
            {
                "name": "Soins Esthétiques & Spa",
                "description": "Massages, traitements du visage et épilations.",
            },
            {
                "name": "Manucure & Pédicure",
                "description": "Beauté des mains et des pieds, vernis semi-permanent, faux ongles.",
            },
            {
                "name": "Tresses & Locks",
                "description": "Spécialistes du cheveu naturel, départ et entretien de dreadlocks.",
            },
        ]

        self.stdout.write("Starting to seed ServiceCategories...")

        created_count = 0
        for cat_data in categories:
            category, created = ServiceCategory.objects.get_or_create(
                name=cat_data["name"],
                defaults={"description": cat_data["description"], "is_active": True},
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Created category: {category.name}"))
                created_count += 1
            else:
                self.stdout.write(self.style.WARNING(f"Category already exists: {category.name}"))

        self.stdout.write(
            self.style.SUCCESS(f"Successfully seeded {created_count} new ServiceCategories.")
        )
