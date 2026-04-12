from django.contrib import admin

from .models import Service, ServiceCategory


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active", "created_at")
    search_fields = ("name",)
    list_filter = ("is_active",)


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "salon", "category", "price", "duration_in_minutes", "is_active")
    search_fields = ("name", "salon__name")
    list_filter = ("category", "is_active", "salon")
    raw_id_fields = ("salon",)
