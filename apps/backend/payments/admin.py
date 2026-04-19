from django.contrib import admin

from .models import PaymentTransaction


@admin.register(PaymentTransaction)
class PaymentTransactionAdmin(admin.ModelAdmin):
    list_display = ("appointment", "method", "amount", "status", "created_at")
    list_filter = ("status", "method", "created_at")
    search_fields = ("phone_number", "provider_reference")
    readonly_fields = ("created_at", "updated_at", "provider_response")
