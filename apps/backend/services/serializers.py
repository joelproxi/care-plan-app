from rest_framework import serializers

from .models import Service, ServiceCategory


class ServiceCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceCategory
        fields = ["id", "name", "description"]
        read_only_fields = ["id"]


class ServiceSerializer(serializers.ModelSerializer):
    category = ServiceCategorySerializer(read_only=True)
    # On permet d'envoyer l'id de catégorie pour la création
    category_id = serializers.UUIDField(write_only=True)
    # Infos du salon sans appel supplémentaire (parcours Service-First)
    salon_name = serializers.CharField(source="salon.name", read_only=True)
    salon_city = serializers.CharField(source="salon.city", read_only=True)

    class Meta:
        model = Service
        fields = [
            "id",
            "salon",
            "salon_name",
            "salon_city",
            "category",
            "category_id",
            "name",
            "description",
            "price",
            "duration_in_minutes",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class CreateServiceInputSerializer(serializers.Serializer):
    salon_id = serializers.UUIDField()
    category_id = serializers.UUIDField()
    name = serializers.CharField(max_length=200)
    description = serializers.CharField(required=False, allow_blank=True, default="")
    price = serializers.DecimalField(max_digits=10, decimal_places=2)
    duration_in_minutes = serializers.IntegerField(default=30)
