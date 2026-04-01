import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_order_empty_cart(client: AsyncClient, auth_headers: dict):
    """Testa criação de pedido com carrinho vazio."""
    response = await client.post("/api/orders/", headers=auth_headers)
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_list_orders_empty(client: AsyncClient, auth_headers: dict):
    """Testa listagem de pedidos vazia."""
    response = await client.get("/api/orders/", headers=auth_headers)
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.asyncio
async def test_orders_require_auth(client: AsyncClient):
    """Testa que pedidos requerem autenticação."""
    response = await client.get("/api/orders/")
    assert response.status_code == 401
