import pytest

from payments.enums import PaymentMethod
from payments.services.payment_gateway import PaymentFactory


@pytest.mark.django_db
class TestPaymentService:
    def test_orange_money_mock_success(self, db):
        gateway = PaymentFactory.get_gateway(PaymentMethod.ORANGE_MONEY.value)
        success, ref, data = gateway.initiate_payment("690000000", 5000.0)

        assert success is True
        assert ref.startswith("OM-")
        assert "debited_amount" in data

    def test_mtn_momo_mock_success(self, db):
        gateway = PaymentFactory.get_gateway(PaymentMethod.MTN_MOMO.value)
        success, ref, data = gateway.initiate_payment("670000000", 3000.0)

        assert success is True
        assert ref.startswith("MOMO-")
        assert data["status"] == "SUCCESSFUL"
