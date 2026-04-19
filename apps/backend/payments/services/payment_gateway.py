import uuid
from abc import ABC, abstractmethod
from typing import Any, Dict, Tuple

from payments.enums import PaymentMethod, PaymentStatus


class PaymentGateway(ABC):
    @abstractmethod
    def initiate_payment(
        self, phone_number: str, amount: float
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Initie un paiement.
        Retourne (is_success, provider_reference, full_response_dict)
        """
        pass


class OrangeMoneyGateway(PaymentGateway):
    def initiate_payment(
        self, phone_number: str, amount: float
    ) -> Tuple[bool, str, Dict[str, Any]]:
        # Mock d'un appel API vers Orange Money API
        ref = f"OM-{uuid.uuid4().hex[:8].upper()}"
        response = {
            "status": "200 OK",
            "message": "Payment successful via Orange Money mock",
            "transaction_id": ref,
            "debited_amount": amount,
        }
        return True, ref, response


class MTNMoMoGateway(PaymentGateway):
    def initiate_payment(
        self, phone_number: str, amount: float
    ) -> Tuple[bool, str, Dict[str, Any]]:
        # Mock d'un appel API vers MTN MoMo API
        ref = f"MOMO-{uuid.uuid4().hex[:8].upper()}"
        response = {
            "status": "SUCCESSFUL",
            "message": "Payment successful via MTN Mobile Money mock",
            "financial_transaction_id": ref,
        }
        return True, ref, response


class PaymentFactory:
    @staticmethod
    def get_gateway(method: str) -> PaymentGateway:
        if method == PaymentMethod.ORANGE_MONEY.value:
            return OrangeMoneyGateway()
        elif method == PaymentMethod.MTN_MOMO.value:
            return MTNMoMoGateway()
        else:
            raise ValueError(f"Methode de paiement non supportée: {method}")


class PaymentService:
    @staticmethod
    def process_payment(transaction) -> bool:
        """
        Prend une PaymentTransaction PENDING, fait l'appel au bon provider via la Factory,
        et met à jour la transaction.
        Retourne True si le paiement est réussi.
        """
        try:
            gateway = PaymentFactory.get_gateway(transaction.method)
            success, ref, raw_response = gateway.initiate_payment(
                phone_number=transaction.phone_number, amount=float(transaction.amount)
            )

            if success:
                transaction.status = PaymentStatus.SUCCESS.value
                transaction.provider_reference = ref
            else:
                transaction.status = PaymentStatus.FAILED.value

            transaction.provider_response = raw_response
            transaction.save()
            return success

        except Exception as e:
            transaction.status = PaymentStatus.FAILED.value
            transaction.provider_response = {"error_internal": str(e)}
            transaction.save()
            return False
