from datetime import time

import pytest
from rest_framework.test import APIClient

from accounts.models import ClientProfile, ProfessionalProfile, ProfessionalType, User
from bookings.models import SalonSchedule, StaffSchedule
from salons.models import Salon, SalonStaff
from services.models import Service, ServiceCategory


@pytest.fixture
def owner_profile(db):
    user = User.objects.create(
        phone_number="+237800000001", first_name="BookOwner", last_name="Test"
    )
    return ProfessionalProfile.objects.create(user=user, type=ProfessionalType.SALON_OWNER)


@pytest.fixture
def staff_profile_1(db):
    user = User.objects.create(phone_number="+237800000002", first_name="Staff1", last_name="Test")
    return ProfessionalProfile.objects.create(user=user, type=ProfessionalType.STAFF)


@pytest.fixture
def staff_profile_2(db):
    user = User.objects.create(phone_number="+237800000003", first_name="Staff2", last_name="Test")
    return ProfessionalProfile.objects.create(user=user, type=ProfessionalType.STAFF)


@pytest.fixture
def client_profile(db):
    user = User.objects.create(phone_number="+237800000004", first_name="Client", last_name="Test")
    return ClientProfile.objects.create(user=user)


@pytest.fixture
def salon(db, owner_profile):
    return Salon.objects.create(name="Booking Salon", owner=owner_profile, address="Test")


@pytest.fixture
def salon_staff_1(salon, staff_profile_1):
    return SalonStaff.objects.create(salon=salon, staff=staff_profile_1, is_active=True)


@pytest.fixture
def salon_staff_2(salon, staff_profile_2):
    return SalonStaff.objects.create(salon=salon, staff=staff_profile_2, is_active=True)


@pytest.fixture
def service(db, salon):
    cat = ServiceCategory.objects.create(name="TestCat")
    return Service.objects.create(
        salon=salon, category=cat, name="Coupe 30m", price=10, duration_in_minutes=30
    )


@pytest.fixture
def auth_client_customer(client_profile):
    client = APIClient()
    client.credentials(HTTP_X_API_KEY="care-plan-secret-key-2026", HTTP_X_APP_ORIGIN="CLIENT_APP")
    client.force_authenticate(user=client_profile.user)
    return client


@pytest.fixture
def setup_schedules(salon, salon_staff_1, salon_staff_2):
    # Salon ouvert de 09:00 à 18:00 tous les jours (Simplifié à 0 = Lundi)
    SalonSchedule.objects.create(
        salon=salon,
        day_of_week=0,
        opening_time=time(9, 0),
        closing_time=time(18, 0),
        is_closed=False,
    )
    # Staff 1 dispo de 09:00 à 12:00
    StaffSchedule.objects.create(
        staff=salon_staff_1,
        day_of_week=0,
        start_time=time(9, 0),
        end_time=time(12, 0),
        is_off=False,
    )
    # Staff 2 dispo de 14:00 à 18:00
    StaffSchedule.objects.create(
        staff=salon_staff_2,
        day_of_week=0,
        start_time=time(14, 0),
        end_time=time(18, 0),
        is_off=False,
    )
