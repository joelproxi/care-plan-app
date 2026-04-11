from django.contrib import admin
from .models import User, OTPCode

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('phone_number', 'first_name', 'last_name', 'role', 'is_verified', 'created_at')
    search_fields = ('phone_number', 'first_name', 'last_name')
    list_filter = ('role', 'is_verified')
    ordering = ('-created_at',)

@admin.register(OTPCode)
class OTPCodeAdmin(admin.ModelAdmin):
    list_display = ('user', 'code', 'expires_at', 'is_used', 'created_at')
    search_fields = ('user__phone_number', 'code')
    list_filter = ('is_used',)
    ordering = ('-created_at',)
