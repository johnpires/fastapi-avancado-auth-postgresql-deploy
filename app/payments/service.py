import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.orders.models import Order
from app.payments.schemas import PaymentRequest, PaymentResponse, WebhookPayload


class PaymentService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def process_payment(
        self, order_id: str, user_id: str, data: PaymentRequest
    ) -> PaymentResponse:
        """Processa pagamento simulado para um pedido."""
        result = await self.db.execute(
            select(Order).where(Order.id == order_id, Order.user_id == user_id)
        )
        order = result.scalar_one_or_none()

        if not order:
            raise ValueError("Pedido não encontrado")
        if order.status != "PENDING":
            raise ValueError("Pedido não está pendente")

        # Simular processamento de pagamento
        transaction_id = str(uuid.uuid4())

        # Em produção, aqui integraria com gateway (Stripe, MercadoPago, etc.)
        order.status = "PAID"

        return PaymentResponse(
            order_id=order.id,
            status="approved",
            amount=order.total,
            method=data.method,
            transaction_id=transaction_id,
        )

    async def handle_webhook(self, payload: WebhookPayload) -> None:
        """Processa webhook de confirmação de pagamento."""
        result = await self.db.execute(
            select(Order).where(Order.id == payload.order_id)
        )
        order = result.scalar_one_or_none()

        if not order:
            raise ValueError("Pedido não encontrado")

        if payload.status == "approved":
            order.status = "PAID"
        elif payload.status == "rejected":
            order.status = "CANCELLED"
