import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_process_payment_invalid_order(client: AsyncClient, auth_headers: dict):
    """Testa pagamento de pedido inexistente."""
    response = await client.post(
        "/api/payments/nonexistent-id",
        json={"method": "credit_card"},
        headers=auth_headers,
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_webhook_invalid_secret(client: AsyncClient):
    """Testa webhook com secret inválido."""
    response = await client.post(
        "/api/payments/webhook",
        json={
            "transaction_id": "tx-123",
            "status": "approved",
            "order_id": "order-123",
        },
        headers={"X-Webhook-Secret": "wrong-secret"},
    )
    assert response.status_code == 401
