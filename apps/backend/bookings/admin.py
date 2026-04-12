from django.contrib import admin

from .models import Appointment, SalonSchedule, StaffSchedule, TimeOff


@admin.register(SalonSchedule)
class SalonScheduleAdmin(admin.ModelAdmin):
    list_display = ("salon", "day_of_week", "opening_time", "closing_time", "is_closed")
    list_filter = ("salon", "day_of_week", "is_closed")


@admin.register(StaffSchedule)
class StaffScheduleAdmin(admin.ModelAdmin):
    list_display = ("staff", "day_of_week", "start_time", "end_time", "is_off")
    list_filter = ("staff", "day_of_week", "is_off")


@admin.register(TimeOff)
class TimeOffAdmin(admin.ModelAdmin):
    list_display = ("salon", "staff", "start_datetime", "end_datetime")
    list_filter = ("salon", "staff")


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("client", "salon", "staff", "service", "start_time", "status")
    list_filter = ("status", "salon", "staff", "start_time")
    search_fields = ("client__user__first_name", "client__user__last_name", "service__name")
    raw_id_fields = ("client", "staff", "salon", "service")
