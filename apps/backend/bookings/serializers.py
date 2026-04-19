from rest_framework import serializers

from .models import Appointment


class AppointmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = [
            "id",
            "client",
            "salon",
            "staff",
            "service",
            "start_time",
            "end_time",
            "status",
            "notes",
            "created_at",
        ]
        read_only_fields = ["id", "status", "end_time", "created_at"]


class CreateAppointmentInputSerializer(serializers.Serializer):
    salon_id = serializers.UUIDField()
    service_id = serializers.UUIDField()
    staff_id = serializers.UUIDField(required=False, allow_null=True)
    start_time = serializers.CharField(max_length=25)  # YYYY-MM-DD HH:MM:SS
    notes = serializers.CharField(required=False, allow_blank=True, default="")


class GetAvailableSlotsInputSerializer(serializers.Serializer):
    salon_id = serializers.UUIDField()
    service_id = serializers.UUIDField()
    date = serializers.DateField()  # YYYY-MM-DD
    staff_id = serializers.UUIDField(required=False, allow_null=True)


class CancelAppointmentInputSerializer(serializers.Serializer):
    reason = serializers.CharField(required=False, allow_blank=True, default="")


class RescheduleAppointmentInputSerializer(serializers.Serializer):
    start_time = serializers.CharField(max_length=25)  # YYYY-MM-DD HH:MM:SS
    staff_id = serializers.UUIDField(required=False, allow_null=True)
