from django.urls import path

from .views import AuthStartView, DebugLastOTPView, TokenRefreshView, VerifyOTPView

urlpatterns = [
    path("start/", AuthStartView.as_view(), name="auth-start"),
    path("verify/", VerifyOTPView.as_view(), name="auth-verify"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("debug/latest-otp/", DebugLastOTPView.as_view(), name="auth-debug-otp"),
]
