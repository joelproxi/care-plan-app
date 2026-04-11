import pytest
from rest_framework.test import APIClient

from accounts.models import User


@pytest.fixture
def api_client():
    """API client with security headers for CLIENT_APP."""
    client = APIClient()
    client.credentials(
        HTTP_X_API_KEY="care-plan-secret-key-2026",
        HTTP_X_APP_ORIGIN="CLIENT_APP"
    )
    return client


@pytest.fixture
def pro_api_client():
    """API client with security headers for STAFF_APP (Pro)."""
    client = APIClient()
    client.credentials(
        HTTP_X_API_KEY="care-plan-secret-key-2026",
        HTTP_X_APP_ORIGIN="STAFF_APP"
    )
    return client


@pytest.fixture
def new_user_data():
    return {
        "phone_number": "+237600000001",
        "first_name": "Test",
        "last_name": "User",
    }


@pytest.fixture
def existing_client_user(db, new_user_data):
    """A user already registered via the Client app."""
    from accounts.services import start_auth
    start_auth(
        phone_number=new_user_data["phone_number"],
        app_origin="CLIENT_APP",
        first_name=new_user_data["first_name"],
        last_name=new_user_data["last_name"],
    )
    return User.objects.get(phone_number=new_user_data["phone_number"])
