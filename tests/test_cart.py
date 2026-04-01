import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_get_empty_cart(client: AsyncClient, auth_headers: dict):
    """Testa carrinho vazio."""
    response = await client.get("/api/cart/", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["items"] == []
    assert data["total"] == 0
    assert data["items_count"] == 0


@pytest.mark.asyncio
async def test_cart_requires_auth(client: AsyncClient):
    """Testa que carrinho requer autenticação."""
    response = await client.get("/api/cart/")
    assert response.status_code == 401
