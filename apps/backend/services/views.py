from django.core.exceptions import ObjectDoesNotExist
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView

from core.enums import ErrorCode, SuccessMessage
from core.pagination import CustomPagination
from core.responses import ErrorResponse, SuccessResponse
from salons.models import Salon

from .models import Service, ServiceCategory
from .serializers import CreateServiceInputSerializer, ServiceCategorySerializer, ServiceSerializer
from .services import create_salon_service
from drf_spectacular.utils import extend_schema


class ServiceCategoryListView(APIView):
    """
    GET: Liste toutes les catégories globales (Accessible à tous).
    """

    permission_classes = [AllowAny]
    serializer_class = ServiceCategorySerializer

    @extend_schema(responses=ServiceCategorySerializer(many=True))
    def get(self, request):
        categories = ServiceCategory.objects.filter(is_active=True).order_by("name")
        serializer = ServiceCategorySerializer(categories, many=True)
        return SuccessResponse(data=serializer.data)


class ServiceListCreateView(APIView):
    """
    GET: Liste les services, filtrable par:
         - `?salon_id=` : services d'un salon spécifique
         - `?category_id=` : services d'une catégorie (parcours Service-First)
         - `?city=` : services dans une ville
         - `?search=` : recherche par nom de service
    POST: Crée un service pour un salon (Gérant uniquement).
    """

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [IsAuthenticated()]

    serializer_class = ServiceSerializer

    @extend_schema(responses=ServiceSerializer(many=True))
    def get(self, request):
        salon_id = request.query_params.get("salon_id")
        category_id = request.query_params.get("category_id")
        city = request.query_params.get("city")
        search = request.query_params.get("search")

        services = Service.objects.filter(is_active=True).select_related("salon", "category").order_by("name")

        if salon_id:
            services = services.filter(salon_id=salon_id)
        if category_id:
            services = services.filter(category_id=category_id)
        if city:
            services = services.filter(salon__city__iexact=city)
        if search:
            services = services.filter(name__icontains=search)

        paginator = CustomPagination()
        paginated_services = paginator.paginate_queryset(services, request)
        serializer = ServiceSerializer(paginated_services, many=True)

        return paginator.get_paginated_response(serializer.data)

    @extend_schema(request=CreateServiceInputSerializer)
    def post(self, request):
        # 1. Validation de la payload
        serializer = CreateServiceInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # 2. Vérification Profil
        try:
            owner_profile = request.user.professional_profile
        except ObjectDoesNotExist:
            return ErrorResponse(
                error_code=ErrorCode.PERMISSION_DENIED,
                message="Vous n'avez pas de profil professionnel.",
                status_code=status.HTTP_403_FORBIDDEN,
            )

        # 3. Récupération Salon
        try:
            salon = Salon.objects.get(id=serializer.validated_data["salon_id"])
        except Salon.DoesNotExist:
            return ErrorResponse(error_code=ErrorCode.NOT_FOUND, message="Salon introuvable.")

        # 4. Service métier
        service = create_salon_service(
            owner=owner_profile,
            salon=salon,
            category_id=serializer.validated_data["category_id"],
            name=serializer.validated_data["name"],
            price=serializer.validated_data["price"],
            duration_in_minutes=serializer.validated_data["duration_in_minutes"],
            description=serializer.validated_data.get("description", ""),
        )

        return SuccessResponse(
            data=ServiceSerializer(service).data,
            message=SuccessMessage.OPERATION_SUCCESSFUL,
            status_code=status.HTTP_201_CREATED,
        )
