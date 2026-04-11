import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from core.enums import ErrorCode


@pytest.mark.django_db
class TestSecurityMiddleware:
    
    def setup_method(self):
        self.client = APIClient()
        self.url = reverse('auth-start')  # Any endpoint protected by middleware

    def test_missing_api_key_rejected(self):
        self.client.credentials(HTTP_X_APP_ORIGIN="CLIENT_APP")
        response = self.client.post(self.url, {}, format='json')
        
        assert response.status_code == 403
        assert response.data["success"] is False
        assert response.data["error"]["code"] == ErrorCode.MISSING_API_KEY.value

    def test_invalid_api_key_rejected(self):
        self.client.credentials(
            HTTP_X_API_KEY="wrong-key",
            HTTP_X_APP_ORIGIN="CLIENT_APP"
        )
        response = self.client.post(self.url, {}, format='json')
        
        assert response.status_code == 403
        assert response.data["error"]["code"] == ErrorCode.INVALID_API_KEY.value

    def test_missing_app_origin_rejected(self):
        self.client.credentials(HTTP_X_API_KEY="care-plan-secret-key-2026")
        response = self.client.post(self.url, {}, format='json')
        
        assert response.status_code == 403
        assert response.data["error"]["code"] == ErrorCode.MISSING_APP_ORIGIN.value

    def test_admin_is_exempt(self):
        # Admin usually doesn't need these headers
        url = '/admin/'
        response = self.client.get(url)
        # Should NOT be 403 from our security middleware (might be 302 redirect to login)
        assert response.status_code != 403
        
        # If it's a DRF response, check that it's not a missing API key error
        if hasattr(response, 'data') and isinstance(response.data, dict):
            if "error" in response.data:
                assert response.data["error"]["code"] != ErrorCode.MISSING_API_KEY.value
