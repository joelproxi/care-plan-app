from rest_framework import serializers


class AuthStartSerializer(serializers.Serializer):
    """
    Unified entry point serializer.
    phone_number is always required.
    first_name / last_name are required only for new users (handled in service layer).
    professional_type is optional, only used by the Pro app.
    """

    phone_number = serializers.CharField(max_length=20)
    first_name = serializers.CharField(max_length=100, required=False)
    last_name = serializers.CharField(max_length=100, required=False)
    professional_type = serializers.ChoiceField(
        choices=["STAFF", "SALON_OWNER"], required=False, default="STAFF"
    )


class VerifyOTPSerializer(serializers.Serializer):
    phone_number = serializers.CharField(max_length=20)
    code = serializers.CharField(max_length=6)
