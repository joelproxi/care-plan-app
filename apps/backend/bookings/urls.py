from django.urls import path

from .views import (
    AppointmentActionView,
    AvailableSlotsView,
    CancelAppointmentView,
    RescheduleAppointmentView,
)

urlpatterns = [
    path("slots/", AvailableSlotsView.as_view(), name="available-slots"),
    path("appointments/", AppointmentActionView.as_view(), name="appointments-create"),
    path(
        "appointments/<uuid:pk>/cancel/",
        CancelAppointmentView.as_view(),
        name="appointments-cancel",
    ),
    path(
        "appointments/<uuid:pk>/reschedule/",
        RescheduleAppointmentView.as_view(),
        name="appointments-reschedule",
    ),
]
