from rest_framework import serializers
from .models import User, OTPCode, UserRole
from django.utils import timezone

from core.enums import ErrorCode
from core.exceptions import AppAPIException

class RegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['phone_number', 'first_name', 'last_name', 'role']
        
    def validate_phone_number(self, value):
        if User.objects.filter(phone_number=value).exists():
            raise AppAPIException(ErrorCode.PHONE_ALREADY_EXISTS)
        return value

class RequestOTPSerializer(serializers.Serializer):
    phone_number = serializers.CharField(max_length=20)
    
    def validate_phone_number(self, value):
        if not User.objects.filter(phone_number=value).exists():
            raise AppAPIException(ErrorCode.USER_NOT_FOUND)
        return value

class VerifyOTPSerializer(serializers.Serializer):
    phone_number = serializers.CharField(max_length=20)
    code = serializers.CharField(max_length=6)
    
    def validate(self, attrs):
        phone_number = attrs.get('phone_number')
        code = attrs.get('code')
        
        try:
            user = User.objects.get(phone_number=phone_number)
        except User.DoesNotExist:
            raise AppAPIException(ErrorCode.USER_NOT_FOUND)
            
        try:
            otp = OTPCode.objects.get(user=user, code=code, is_used=False)
        except OTPCode.DoesNotExist:
            raise AppAPIException(ErrorCode.INVALID_OTP)
            
        if otp.expires_at < timezone.now():
            raise AppAPIException(ErrorCode.EXPIRED_OTP)
            
        # Store for use in views
        attrs['user'] = user
        attrs['otp'] = otp
        return attrs
