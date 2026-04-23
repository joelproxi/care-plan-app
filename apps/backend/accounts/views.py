from django.conf import settings
from django.utils.translation import gettext_lazy as _
from drf_spectacular.utils import OpenApiTypes, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenRefreshView as SimpleJWTTokenRefreshView

from core.enums import ErrorCode, SuccessMessage
from core.responses import ErrorResponse, SuccessResponse

from .models import OTPCode
from .serializers import AuthStartSerializer, VerifyOTPSerializer
from .services import start_auth, verify_otp_and_generate_tokens


class AuthStartView(APIView):
    """
    Uber-style unified auth endpoint.
    Handles both registration and login based on X-App-Origin header.
    """

    authentication_classes = []
    permission_classes = [AllowAny]
    serializer_class = AuthStartSerializer

    @extend_schema(request=AuthStartSerializer)
    def post(self, request):
        serializer = AuthStartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        app_origin = request.headers.get("X-App-Origin", "CLIENT_APP")

        result = start_auth(
            phone_number=serializer.validated_data["phone_number"],
            app_origin=app_origin,
            first_name=serializer.validated_data.get("first_name"),
            last_name=serializer.validated_data.get("last_name"),
            professional_type=serializer.validated_data.get("professional_type", "STAFF"),
        )

        if result["is_new_user"]:
            return SuccessResponse(
                data=result,
                message=SuccessMessage.USER_REGISTERED,
                status_code=status.HTTP_201_CREATED,
            )

        return SuccessResponse(
            data=result,
            message=SuccessMessage.OTP_SENT,
        )


class VerifyOTPView(APIView):
    """Verifies OTP code and returns JWT tokens."""

    authentication_classes = []
    permission_classes = [AllowAny]
    serializer_class = VerifyOTPSerializer

    @extend_schema(request=VerifyOTPSerializer)
    def post(self, request):
        serializer = VerifyOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        token_data = verify_otp_and_generate_tokens(
            phone_number=serializer.validated_data["phone_number"],
            code=serializer.validated_data["code"],
        )

        return SuccessResponse(
            data=token_data,
            message=SuccessMessage.OTP_VERIFIED,
        )


class TokenRefreshView(SimpleJWTTokenRefreshView):
    """Custom Token Refresh View that returns data in our standardized format."""

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        return SuccessResponse(
            data=response.data,
            message=SuccessMessage.OPERATION_SUCCESSFUL,
        )


class DebugLastOTPView(APIView):
    """
    LOCAL TESTING ONLY: Returns the last generated active OTP.
    Only available when settings.DEBUG is True.
    """

    authentication_classes = []
    permission_classes = [AllowAny]
    serializer_class = None

    @extend_schema(responses={200: OpenApiTypes.OBJECT})
    def get(self, request):
        if not settings.DEBUG:
            return ErrorResponse(error_code=ErrorCode.NOT_FOUND, status_code=404)

        phone_number = request.query_params.get("phone_number")
        if not phone_number:
            return ErrorResponse(
                error_code=ErrorCode.VALIDATION_ERROR,
                message=_("Le paramètre phone_number est requis."),
            )

        otp = (
            OTPCode.objects.filter(user__phone_number=phone_number, is_used=False)
            .order_by("-created_at")
            .first()
        )

        if not otp:
            return ErrorResponse(error_code=ErrorCode.NOT_FOUND, status_code=404)

        return SuccessResponse(data={"code": otp.code, "expires_at": str(otp.expires_at)})
