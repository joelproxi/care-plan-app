from django.urls import path

from .views import SalonDetailView, SalonListCreateView

urlpatterns = [
    path("", SalonListCreateView.as_view(), name="salon-list-create"),
    path("<uuid:pk>/", SalonDetailView.as_view(), name="salon-detail"),
]
