import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_list_products(client: AsyncClient):
    """Testa listagem de produtos."""
    response = await client.get("/api/products/")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data


@pytest.mark.asyncio
async def test_get_product_not_found(client: AsyncClient):
    """Testa busca de produto inexistente."""
    response = await client.get("/api/products/nonexistent-id")
    assert response.status_code == 404
