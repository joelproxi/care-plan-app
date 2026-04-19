from rest_framework import serializers

from .models import Salon, SalonPhoto, SalonStaff


class SalonPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = SalonPhoto
        fields = ["id", "image", "is_cover", "created_at"]
        read_only_fields = ["id", "created_at"]


class SalonStaffSerializer(serializers.ModelSerializer):
    staff_id = serializers.CharField(source="staff.id", read_only=True)
    staff_name = serializers.SerializerMethodField()

    class Meta:
        model = SalonStaff
        fields = ["id", "staff_id", "staff_name", "is_active", "joined_at"]
        read_only_fields = ["id", "staff_id", "joined_at"]

    def get_staff_name(self, obj):
        return f"{obj.staff.user.first_name} {obj.staff.user.last_name}"


class SalonSerializer(serializers.ModelSerializer):
    owner_id = serializers.CharField(source="owner.id", read_only=True)
    photos = SalonPhotoSerializer(many=True, read_only=True)
    staff_members = SalonStaffSerializer(many=True, read_only=True)

    class Meta:
        model = Salon
        fields = [
            "id",
            "name",
            "description",
            "owner_id",
            "address",
            "city",
            "latitude",
            "longitude",
            "is_active",
            "photos",
            "staff_members",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "owner_id", "created_at", "updated_at"]


class CreateSalonSerializer(serializers.Serializer):
    """
    Serializer purely for validation during creation.
    Business logic will be handled in the service.
    """

    name = serializers.CharField(max_length=150)
    description = serializers.CharField(required=False, allow_blank=True)
    address = serializers.CharField(max_length=255)
    city = serializers.CharField(max_length=50, required=False, default="Douala")
    latitude = serializers.DecimalField(
        max_digits=9, decimal_places=6, required=False, allow_null=True
    )
    longitude = serializers.DecimalField(
        max_digits=9, decimal_places=6, required=False, allow_null=True
    )
