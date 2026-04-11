from django.urls import path
from .views import RegisterView, RequestOTPView, VerifyOTPView, DebugLastOTPView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='auth-register'),
    path('request-otp/', RequestOTPView.as_view(), name='auth-request-otp'),
    path('verify-otp/', VerifyOTPView.as_view(), name='auth-verify-otp'),
    path('debug/latest-otp/', DebugLastOTPView.as_view(), name='auth-debug-otp'),
]
