from django.urls import path

from .views import AppointmentActionView, AvailableSlotsView

urlpatterns = [
    path("slots/", AvailableSlotsView.as_view(), name="available-slots"),
    path("appointments/", AppointmentActionView.as_view(), name="appointments-create"),
]
