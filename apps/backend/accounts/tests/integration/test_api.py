import pytest
from django.urls import reverse

from accounts.models import OTPCode
from core.enums import SuccessMessage


@pytest.mark.django_db
class TestUnifiedAuthAPI:
    def test_start_new_user_client_app(self, api_client, new_user_data):
        """POST /auth/start/ from Client app with new user → 201 Created."""
        url = reverse("auth-start")
        response = api_client.post(url, new_user_data, format="json")

        assert response.status_code == 201
        assert response.data["success"] is True
        assert response.data["data"]["is_new_user"] is True
        assert response.data["message"] == SuccessMessage.USER_REGISTERED.value

    def test_start_new_user_pro_app(self, pro_api_client, new_user_data):
        """POST /auth/start/ from Pro app with new user → 201 Created."""
        url = reverse("auth-start")
        new_user_data["professional_type"] = "SALON_OWNER"
        response = pro_api_client.post(url, new_user_data, format="json")

        assert response.status_code == 201
        assert response.data["success"] is True
        assert response.data["data"]["is_new_user"] is True

    def test_start_returning_user(self, api_client, new_user_data):
        """POST /auth/start/ with existing user → 200 OK (login flow)."""
        url = reverse("auth-start")
        # First call: register
        api_client.post(url, new_user_data, format="json")
        # Second call: login
        payload = {"phone_number": new_user_data["phone_number"]}
        response = api_client.post(url, payload, format="json")

        assert response.status_code == 200
        assert response.data["data"]["is_new_user"] is False
        assert response.data["message"] == SuccessMessage.OTP_SENT.value

    def test_cross_app_registration(self, api_client, pro_api_client, new_user_data):
        """Register on Client app, then register same number on Pro app."""
        url = reverse("auth-start")
        # Register as client
        api_client.post(url, new_user_data, format="json")
        # Register same number as pro
        payload = {"phone_number": new_user_data["phone_number"]}
        response = pro_api_client.post(url, payload, format="json")

        assert response.status_code == 200
        assert response.data["data"]["is_new_user"] is False

    def test_verify_otp_returns_tokens(self, api_client, new_user_data):
        """POST /auth/verify/ with correct OTP → returns JWT tokens."""
        # Start auth
        start_url = reverse("auth-start")
        api_client.post(start_url, new_user_data, format="json")

        from accounts.models import User

        user = User.objects.get(phone_number=new_user_data["phone_number"])
        otp = OTPCode.objects.get(user=user, is_used=False)

        verify_url = reverse("auth-verify")
        response = api_client.post(
            verify_url,
            {
                "phone_number": new_user_data["phone_number"],
                "code": otp.code,
            },
            format="json",
        )

        assert response.status_code == 200
        assert response.data["success"] is True
        assert "access" in response.data["data"]
        assert "refresh" in response.data["data"]
        assert "CLIENT" in response.data["data"]["user"]["roles"]

    def test_token_refresh(self, api_client, new_user_data):
        """POST /auth/token/refresh/ with valid refresh token → new access token."""
        # Start + Verify to get tokens
        start_url = reverse("auth-start")
        api_client.post(start_url, new_user_data, format="json")

        from accounts.models import User

        user = User.objects.get(phone_number=new_user_data["phone_number"])
        otp = OTPCode.objects.get(user=user, is_used=False)

        verify_url = reverse("auth-verify")
        login_response = api_client.post(
            verify_url,
            {
                "phone_number": new_user_data["phone_number"],
                "code": otp.code,
            },
            format="json",
        )

        refresh_token = login_response.data["data"]["refresh"]

        refresh_url = reverse("token-refresh")
        response = api_client.post(refresh_url, {"refresh": refresh_token}, format="json")

        assert response.status_code == 200
        assert response.data["success"] is True
        assert "access" in response.data["data"]
