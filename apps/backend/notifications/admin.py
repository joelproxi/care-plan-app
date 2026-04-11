from django.contrib import admin

from .models import NotificationLog


@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    list_display = ("channel", "recipient", "status", "created_at", "short_content")
    list_filter = ("channel", "status", "created_at")
    search_fields = ("recipient", "content", "client__user__first_name")
    readonly_fields = ("created_at", "updated_at", "provider_response")

    def short_content(self, obj):
        if len(obj.content) > 50:
            return obj.content[:50] + "..."
        return obj.content

    short_content.short_description = "Content"
