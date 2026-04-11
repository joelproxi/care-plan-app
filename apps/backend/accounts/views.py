from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.conf import settings

from core.enums import ErrorCode, SuccessMessage
from core.responses import ErrorResponse, SuccessResponse

from .models import User, OTPCode
from .serializers import RegisterSerializer, RequestOTPSerializer, VerifyOTPSerializer
from .services import generate_and_send_otp


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = (AllowAny,)
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Create unverified user
        user = serializer.save(is_verified=False)
        user.set_unusable_password()
        user.save()

        # Generate and "send" OTP
        generate_and_send_otp(user)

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

        user = User.objects.get(phone_number=serializer.validated_data["phone_number"])
        generate_and_send_otp(user)

        return SuccessResponse(message=SuccessMessage.OTP_SENT)


class VerifyOTPView(APIView):
    permission_classes = (AllowAny,)

    def post(self, request):
        serializer = VerifyOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data["user"]
        otp = serializer.validated_data["otp"]

        # Mark OTP as used
        otp.is_used = True
        otp.save()

        # Mark User as verified if not already
        if not user.is_verified:
            user.is_verified = True
            user.save()

        # Generate JWT Tokens
        refresh = RefreshToken.for_user(user)

        return SuccessResponse(
            data={
                "refresh": str(refresh),
                "access": str(refresh.access_token),
                "user": {
                    "id": str(user.id),
                    "phone_number": user.phone_number,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "role": user.role,
                },
            },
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
