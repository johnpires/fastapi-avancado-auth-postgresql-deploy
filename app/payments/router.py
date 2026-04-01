from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.ext.asyncio import AsyncSession
import hmac
import hashlib

from app.config import get_settings
from app.database import get_db
from app.auth.dependencies import get_current_user
from app.auth.schemas import TokenData
from app.payments.schemas import PaymentRequest, PaymentResponse, WebhookPayload
from app.payments.service import PaymentService

router = APIRouter()
settings = get_settings()


@router.post("/{order_id}", response_model=PaymentResponse)
async def process_payment(
    order_id: str,
    data: PaymentRequest,
    current_user: TokenData = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Processa pagamento de um pedido."""
    service = PaymentService(db)
    try:
        return await service.process_payment(order_id, current_user.user_id, data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/webhook", status_code=status.HTTP_200_OK)
async def payment_webhook(
    payload: WebhookPayload,
    x_webhook_secret: str = Header(None),
    db: AsyncSession = Depends(get_db),
):
    """Webhook para confirmação de pagamento."""
    # Validar webhook secret
    if x_webhook_secret != settings.PAYMENT_WEBHOOK_SECRET:
        raise HTTPException(status_code=401, detail="Webhook secret inválido")

    service = PaymentService(db)
    try:
        await service.handle_webhook(payload)
        return {"status": "processed"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
