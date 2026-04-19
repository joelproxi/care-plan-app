from django.urls import path

from .views import ServiceCategoryListView, ServiceListCreateView

urlpatterns = [
    path("categories/", ServiceCategoryListView.as_view(), name="service-category-list"),
    path("", ServiceListCreateView.as_view(), name="service-list-create"),
]
