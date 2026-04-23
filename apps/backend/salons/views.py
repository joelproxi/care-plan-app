from django.core.exceptions import ObjectDoesNotExist
from django.utils.translation import gettext_lazy as _
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from core.enums import ErrorCode, SuccessMessage
from core.pagination import CustomPagination
from core.responses import ErrorResponse, SuccessResponse

from .models import Salon
from .serializers import CreateSalonSerializer, SalonSerializer
from .services import create_salon


class SalonListCreateView(APIView):
    """
    GET: Liste les salons (avec pagination).
    POST: Crée un nouveau salon (réservé aux SALON_OWNER).
    """

    permission_classes = [IsAuthenticated]
    serializer_class = SalonSerializer

    @extend_schema(operation_id="salons_list")
    def get(self, request):
        salons = Salon.objects.filter(is_active=True).order_by("-created_at")

        paginator = CustomPagination()
        paginated_salons = paginator.paginate_queryset(salons, request)
        serializer = SalonSerializer(paginated_salons, many=True)

        return paginator.get_paginated_response(serializer.data)

    @extend_schema(request=CreateSalonSerializer)
    def post(self, request):
        # 1. Validation des données
        serializer = CreateSalonSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # 2. Vérification que l'utilisateur possède un profil Professionnel
        try:
            owner_profile = request.user.professional_profile
        except ObjectDoesNotExist:
            return ErrorResponse(
                error_code=ErrorCode.PERMISSION_DENIED,
                message=_("Vous n'avez pas de profil professionnel."),
                status_code=status.HTTP_403_FORBIDDEN,
            )

        # La vérification de `SALON_OWNER` est faite dans le service,
        # mais on peut aussi vérifier avant d'appeler le service si on veut.

        # 3. Logique de création via la couche Service
        salon = create_salon(
            owner=owner_profile,
            name=serializer.validated_data["name"],
            address=serializer.validated_data["address"],
            description=serializer.validated_data.get("description", ""),
            city=serializer.validated_data.get("city", "Douala"),
            latitude=serializer.validated_data.get("latitude"),
            longitude=serializer.validated_data.get("longitude"),
        )

        return SuccessResponse(
            data=SalonSerializer(salon).data,
            message=SuccessMessage.OPERATION_SUCCESSFUL,
            status_code=status.HTTP_201_CREATED,
        )


class SalonDetailView(APIView):
    """
    GET: Récupère les détails d'un salon via son ID.
    """

    permission_classes = [IsAuthenticated]
    serializer_class = SalonSerializer

    @extend_schema(operation_id="salons_retrieve")
    def get(self, request, pk):
        try:
            salon = Salon.objects.get(pk=pk, is_active=True)
            serializer = SalonSerializer(salon)
            return SuccessResponse(data=serializer.data)
        except Salon.DoesNotExist:
            return ErrorResponse(
                error_code=ErrorCode.NOT_FOUND,
                message=_("Ce salon n'existe pas ou est désactivé."),
                status_code=status.HTTP_404_NOT_FOUND,
            )
