from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.conf import settings

from core.enums import ErrorCode, SuccessMessage
from core.responses import ErrorResponse, SuccessResponse

from .models import User, OTPCode
from .serializers import RegisterSerializer, RequestOTPSerializer, VerifyOTPSerializer
from .services import (
    create_user_and_send_otp,
    process_otp_request,
    verify_otp_and_generate_tokens,
)


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = (AllowAny,)
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = create_user_and_send_otp(serializer.validated_data)

        return SuccessResponse(
            data={"phone_number": user.phone_number},
            message=SuccessMessage.USER_REGISTERED,
            status_code=status.HTTP_201_CREATED,
        )


class RequestOTPView(APIView):
    permission_classes = (AllowAny,)

    def post(self, request):
        serializer = RequestOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        process_otp_request(serializer.validated_data["phone_number"])

        return SuccessResponse(message=SuccessMessage.OTP_SENT)


class VerifyOTPView(APIView):
    permission_classes = (AllowAny,)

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


class DebugLastOTPView(APIView):
    """
    LOCAL TESTING ONLY: Returns the last generated active OTP.
    Since sending SMS is mocked for testing, this helps to retrieve the code via API.
    """

    permission_classes = (AllowAny,)

    def get(self, request):
        if not settings.DEBUG:
            return ErrorResponse(
                error_code=ErrorCode.PERMISSION_DENIED,
                message="Not available in production.",
                status_code=status.HTTP_403_FORBIDDEN,
            )

        phone_number = request.query_params.get("phone_number")
        if not phone_number:
            return ErrorResponse(
                error_code=ErrorCode.VALIDATION_ERROR,
                message="Please provide phone_number query param.",
            )

        try:
            user = User.objects.get(phone_number=phone_number)
            otp = OTPCode.objects.filter(user=user, is_used=False).latest("created_at")
            return SuccessResponse(
                data={
                    "phone_number": user.phone_number,
                    "last_otp_code": otp.code,
                    "expires_at": otp.expires_at,
                }
            )
        except User.DoesNotExist:
            return ErrorResponse(
                error_code=ErrorCode.USER_NOT_FOUND,
                status_code=status.HTTP_404_NOT_FOUND,
            )
        except OTPCode.DoesNotExist:
            return ErrorResponse(
                error_code=ErrorCode.NOT_FOUND,
                message="No active OTP found for this user.",
                status_code=status.HTTP_404_NOT_FOUND,
            )
