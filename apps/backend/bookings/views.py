from django.core.exceptions import ObjectDoesNotExist
from django.utils.translation import gettext_lazy as _
from drf_spectacular.utils import OpenApiTypes, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView

from core.enums import ErrorCode, SuccessMessage
from core.responses import ErrorResponse, SuccessResponse
from salons.models import Salon, SalonStaff
from services.models import Service

from .serializers import (
    AppointmentSerializer,
    CancelAppointmentInputSerializer,
    CreateAppointmentInputSerializer,
    GetAvailableSlotsInputSerializer,
    RescheduleAppointmentInputSerializer,
)
from .services.booking_service import create_appointment
from .services.cancellation_service import cancel_appointment
from .services.reschedule_service import reschedule_appointment
from .services.slot_service import get_available_slots


class AvailableSlotsView(APIView):
    """
    GET: Retourne les créneaux horaires disponibles. (Public)
    Query params: salon_id, service_id, date, (optionnel: staff_id)
    """

    permission_classes = [AllowAny]
    serializer_class = GetAvailableSlotsInputSerializer

    @extend_schema(responses={200: OpenApiTypes.OBJECT})
    def get(self, request):
        serializer = GetAvailableSlotsInputSerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)

        salon_id = serializer.validated_data["salon_id"]
        service_id = serializer.validated_data["service_id"]
        target_date = serializer.validated_data["date"]
        staff_id = serializer.validated_data.get("staff_id")

        try:
            salon = Salon.objects.get(id=salon_id)
            service = Service.objects.get(id=service_id)
        except ObjectDoesNotExist:
            return ErrorResponse(
                error_code=ErrorCode.NOT_FOUND,
                message=_("Salon ou Service introuvable."),
            )

        if service.salon_id != salon.id:
            return ErrorResponse(
                error_code=ErrorCode.VALIDATION_ERROR,
                message=_("Ce service n'appartient pas à ce salon."),
            )

        staff = None
        if staff_id:
            try:
                staff = SalonStaff.objects.get(id=staff_id, salon=salon)
            except SalonStaff.DoesNotExist:
                return ErrorResponse(
                    error_code=ErrorCode.NOT_FOUND, message=_("Employé introuvable dans ce salon.")
                )

        slots = get_available_slots(salon, service, target_date, staff)

        return SuccessResponse(data=slots)


class AppointmentActionView(APIView):
    """
    POST: Réserver un créneau (pour les Clients uniquement).
    """

    permission_classes = [IsAuthenticated]
    serializer_class = CreateAppointmentInputSerializer

    @extend_schema(request=CreateAppointmentInputSerializer)
    def post(self, request):
        serializer = CreateAppointmentInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            client_profile = request.user.client_profile
        except ObjectDoesNotExist:
            return ErrorResponse(
                error_code=ErrorCode.PERMISSION_DENIED,
                message=_("Vous devez avoir un profil Client pour réserver."),
                status_code=status.HTTP_403_FORBIDDEN,
            )

        try:
            salon = Salon.objects.get(id=serializer.validated_data["salon_id"])
            service = Service.objects.get(id=serializer.validated_data["service_id"])
        except ObjectDoesNotExist:
            return ErrorResponse(
                error_code=ErrorCode.NOT_FOUND,
                message="Salon ou Service introuvable.",
            )

        if service.salon_id != salon.id:
            return ErrorResponse(
                error_code=ErrorCode.VALIDATION_ERROR,
                message=_("Ce service n'appartient pas à ce salon."),
            )

        staff = None
        staff_id = serializer.validated_data.get("staff_id")
        if staff_id:
            try:
                staff = SalonStaff.objects.get(id=staff_id, salon=salon)
            except SalonStaff.DoesNotExist:
                return ErrorResponse(
                    error_code=ErrorCode.NOT_FOUND, message=_("Employé introuvable dans ce salon.")
                )

        appt = create_appointment(
            client=client_profile,
            salon=salon,
            service=service,
            start_time_str=serializer.validated_data["start_time"],
            notes=serializer.validated_data["notes"],
            target_staff=staff,
            payment_method=serializer.validated_data.get("payment_method"),
            payment_phone=serializer.validated_data.get("payment_phone"),
        )

        return SuccessResponse(
            data=AppointmentSerializer(appt).data,
            message=SuccessMessage.OPERATION_SUCCESSFUL,
            status_code=status.HTTP_201_CREATED,
        )


class CancelAppointmentView(APIView):
    """
    POST: Annuler un rendez-vous légitimement possédé (Client ou Staff/Gérant).
    """

    permission_classes = [IsAuthenticated]
    serializer_class = CancelAppointmentInputSerializer

    @extend_schema(request=CancelAppointmentInputSerializer)
    def post(self, request, pk):
        serializer = CancelAppointmentInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        appt = cancel_appointment(
            appointment_id=str(pk),
            user=request.user,
            reason=serializer.validated_data.get("reason", ""),
        )

        return SuccessResponse(
            data=AppointmentSerializer(appt).data,
            message=_("Rendez-vous annulé avec succès."),
        )


class RescheduleAppointmentView(APIView):
    """
    POST: Repousser / Changer l'horaire d'un rendez-vous.
    """

    permission_classes = [IsAuthenticated]
    serializer_class = RescheduleAppointmentInputSerializer

    @extend_schema(request=RescheduleAppointmentInputSerializer)
    def post(self, request, pk):
        serializer = RescheduleAppointmentInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        staff_id = serializer.validated_data.get("staff_id")
        target_staff = None
        if staff_id:
            try:
                target_staff = SalonStaff.objects.get(id=staff_id)  # type: ignore[unresolved-attribute]
            except SalonStaff.DoesNotExist:  # type: ignore[unresolved-attribute]
                return ErrorResponse(
                    error_code=ErrorCode.NOT_FOUND, message=_("Employé introuvable.")
                )

        appt = reschedule_appointment(
            appointment_id=str(pk),
            user=request.user,
            new_start_time_str=serializer.validated_data["start_time"],
            new_target_staff=target_staff,
        )

        return SuccessResponse(
            data=AppointmentSerializer(appt).data,
            message=_("Rendez-vous reporté avec succès."),
        )
