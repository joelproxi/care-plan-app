import pytest

from accounts.models import ClientProfile, OTPCode, ProfessionalProfile, User
from accounts.services import start_auth, verify_otp_and_generate_tokens
from core.enums import ErrorCode
from core.exceptions import AppAPIException


@pytest.mark.django_db
class TestStartAuth:
    def test_new_user_client_app(self, new_user_data):
        """New user from Client app → creates User + ClientProfile."""
        result = start_auth(
            phone_number=new_user_data["phone_number"],
            app_origin="CLIENT_APP",
            first_name=new_user_data["first_name"],
            last_name=new_user_data["last_name"],
        )

        assert result["is_new_user"] is True
        user = User.objects.get(phone_number=new_user_data["phone_number"])
        assert ClientProfile.objects.filter(user=user).exists()
        assert OTPCode.objects.filter(user=user).exists()

    def test_new_user_pro_app(self, new_user_data):
        """New user from Pro app → creates User + ProfessionalProfile."""
        result = start_auth(
            phone_number=new_user_data["phone_number"],
            app_origin="STAFF_APP",
            first_name=new_user_data["first_name"],
            last_name=new_user_data["last_name"],
            professional_type="SALON_OWNER",
        )

        assert result["is_new_user"] is True
        user = User.objects.get(phone_number=new_user_data["phone_number"])
        assert ProfessionalProfile.objects.filter(user=user, type="SALON_OWNER").exists()

    def test_existing_client_registers_as_pro(self, existing_client_user):
        """User already registered as Client → registers on Pro app with same number."""
        result = start_auth(
            phone_number=existing_client_user.phone_number,
            app_origin="STAFF_APP",
            professional_type="STAFF",
        )

        assert result["is_new_user"] is False
        assert ClientProfile.objects.filter(user=existing_client_user).exists()
        assert ProfessionalProfile.objects.filter(user=existing_client_user).exists()

    def test_returning_user_login(self, existing_client_user):
        """User already registered as Client → opens Client app again (login flow)."""
        result = start_auth(
            phone_number=existing_client_user.phone_number,
            app_origin="CLIENT_APP",
        )

        assert result["is_new_user"] is False
        # Should have 2 OTP codes (1 from fixture creation, 1 from this login)
        assert OTPCode.objects.filter(user=existing_client_user).count() == 2

    def test_new_user_without_name_fails(self):
        """New user without first/last name → raises validation error."""
        with pytest.raises(AppAPIException) as excinfo:
            start_auth(phone_number="+237699999999", app_origin="CLIENT_APP")
        assert excinfo.value.code == ErrorCode.VALIDATION_ERROR


@pytest.mark.django_db
class TestVerifyOTP:
    def test_verify_otp_success_with_roles(self, new_user_data):
        """Verify OTP → returns tokens with correct roles array."""
        start_auth(
            phone_number=new_user_data["phone_number"],
            app_origin="CLIENT_APP",
            first_name=new_user_data["first_name"],
            last_name=new_user_data["last_name"],
        )
        user = User.objects.get(phone_number=new_user_data["phone_number"])
        otp = OTPCode.objects.get(user=user, is_used=False)

        result = verify_otp_and_generate_tokens(user.phone_number, otp.code)

        assert "access" in result
        assert "refresh" in result
        assert "CLIENT" in result["user"]["roles"]
        user.refresh_from_db()
        assert user.is_verified is True

    def test_verify_otp_multi_profile_roles(self, existing_client_user):
        """User with both profiles → roles array contains both."""
        # Add pro profile
        start_auth(
            phone_number=existing_client_user.phone_number,
            app_origin="STAFF_APP",
            professional_type="STAFF",
        )
        otp = OTPCode.objects.filter(user=existing_client_user, is_used=False).first()

        result = verify_otp_and_generate_tokens(existing_client_user.phone_number, otp.code)

        assert "CLIENT" in result["user"]["roles"]
        assert "STAFF" in result["user"]["roles"]

    @pytest.mark.parametrize(
        "phone_number, code, expected_error",
        [
            ("+237600000001", "000000", ErrorCode.INVALID_OTP),
            ("+237699999999", "123456", ErrorCode.USER_NOT_FOUND),
        ],
        ids=["invalid_code", "non_existent_user"],
    )
    def test_verify_otp_failures(self, db, new_user_data, phone_number, code, expected_error):
        """Test various OTP verification failure scenarios."""
        if phone_number == new_user_data["phone_number"]:
            start_auth(
                phone_number=new_user_data["phone_number"],
                app_origin="CLIENT_APP",
                first_name=new_user_data["first_name"],
                last_name=new_user_data["last_name"],
            )

        with pytest.raises(AppAPIException) as excinfo:
            verify_otp_and_generate_tokens(phone_number, code)
        assert excinfo.value.code == expected_error
