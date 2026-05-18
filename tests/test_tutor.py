"""Tests for EdTech AI Tutor API."""

import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock, patch
from app.main import app


@pytest.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_health_check(client):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_root(client):
    response = await client.get("/")
    assert response.status_code == 200
    assert "EdTech AI Tutor" in response.json()["service"]


@pytest.mark.asyncio
async def test_register_student(client):
    payload = {
        "name": "Test Student",
        "email": "test@example.com",
        "grade_level": 9,
        "learning_style": "visual"
    }
    response = await client.post("/api/v1/tutor/students", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test Student"
    assert data["id"].startswith("stu_")


@pytest.mark.asyncio
async def test_student_not_found(client):
    response = await client.get("/api/v1/tutor/students/nonexistent_id")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_duplicate_email(client):
    payload = {"name": "Alice", "email": "alice@test.com", "grade_level": 5}
    await client.post("/api/v1/tutor/students", json=payload)
    response = await client.post("/api/v1/tutor/students", json=payload)
    assert response.status_code == 409
