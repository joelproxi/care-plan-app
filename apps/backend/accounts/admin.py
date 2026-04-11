from django.contrib import admin

from .models import ClientProfile, OTPCode, ProfessionalProfile, User


class ClientProfileInline(admin.StackedInline):
    model = ClientProfile
    can_delete = False


class ProfessionalProfileInline(admin.StackedInline):
    model = ProfessionalProfile
    can_delete = False


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('phone_number', 'first_name', 'last_name', 'is_verified', 'created_at')
    search_fields = ('phone_number', 'first_name', 'last_name')
    list_filter = ('is_verified',)
    ordering = ('-created_at',)
    inlines = [ClientProfileInline, ProfessionalProfileInline]


@admin.register(OTPCode)
class OTPCodeAdmin(admin.ModelAdmin):
    list_display = ('user', 'code', 'expires_at', 'is_used', 'created_at')
    search_fields = ('user__phone_number', 'code')
    list_filter = ('is_used',)
    ordering = ('-created_at',)
