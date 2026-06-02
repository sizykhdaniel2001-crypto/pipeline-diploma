"""
Тесты для FastAPI приложения.
Проверяют эндпоинты health, version и корневой.
"""

import pytest
from httpx import ASGITransport, AsyncClient
from main import app


@pytest.fixture
async def async_client():
    """Создаёт асинхронный HTTP-клиент для тестирования."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.mark.asyncio
async def test_root_endpoint(async_client):
    """Проверяем корневой эндпоинт."""
    response = await async_client.get("/api/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data
    assert "documentation" in data
    assert data["version"] == "0.1.0-dev"


@pytest.mark.asyncio
async def test_version_endpoint(async_client):
    """Проверяем эндпоинт версии."""
    response = await async_client.get("/api/version")
    assert response.status_code == 200
    data = response.json()
    assert data["app"] == "CI/CD Pipeline Demo API"
    assert "version" in data
    assert "environment" in data
    assert "python_version" in data


@pytest.mark.asyncio
async def test_health_endpoint(async_client):
    """Проверяем healthcheck (может вернуть 503 без MongoDB)."""
    response = await async_client.get("/api/health")
    # Без MongoDB в CI healthcheck вернёт 503 — это нормально
    assert response.status_code in [200, 503]