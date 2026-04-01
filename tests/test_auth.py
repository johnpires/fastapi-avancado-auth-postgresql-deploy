import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register(client: AsyncClient):
    """Testa registro de novo usuário."""
    response = await client.post(
        "/api/auth/register",
        json={
            "name": "John Doe",
            "email": "john@example.com",
            "password": "SecurePass123!",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient):
    """Testa que emails duplicados são rejeitados."""
    user_data = {
        "name": "John",
        "email": "john@example.com",
        "password": "SecurePass123!",
    }
    await client.post("/api/auth/register", json=user_data)
    response = await client.post("/api/auth/register", json=user_data)
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_login(client: AsyncClient):
    """Testa login com credenciais válidas."""
    await client.post(
        "/api/auth/register",
        json={
            "name": "John",
            "email": "john@example.com",
            "password": "SecurePass123!",
        },
    )
    response = await client.post(
        "/api/auth/login",
        json={"email": "john@example.com", "password": "SecurePass123!"},
    )
    assert response.status_code == 200
    assert "access_token" in response.json()


@pytest.mark.asyncio
async def test_login_invalid_credentials(client: AsyncClient):
    """Testa login com credenciais inválidas."""
    response = await client.post(
        "/api/auth/login",
        json={"email": "wrong@example.com", "password": "WrongPass123!"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_refresh_token(client: AsyncClient):
    """Testa renovação de token."""
    reg_response = await client.post(
        "/api/auth/register",
        json={
            "name": "John",
            "email": "john@example.com",
            "password": "SecurePass123!",
        },
    )
    refresh_token = reg_response.json()["refresh_token"]

    response = await client.post(
        "/api/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert response.status_code == 200
    assert "access_token" in response.json()
