from pydantic import BaseModel
from decimal import Decimal


class PaymentRequest(BaseModel):
    method: str = "credit_card"  # credit_card, pix, boleto


class PaymentResponse(BaseModel):
    order_id: str
    status: str
    amount: Decimal
    method: str
    transaction_id: str


class WebhookPayload(BaseModel):
    transaction_id: str
    status: str  # approved, rejected
    order_id: str
