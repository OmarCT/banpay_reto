import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.core.config import Settings


@pytest.fixture()
def client(tmp_path, monkeypatch):
    db_path = tmp_path / "test_app.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_path}")
    monkeypatch.setenv("API_KEY", "test-api-key")
    settings = Settings()
    app = create_app(settings=settings)
    with TestClient(app) as test_client:
        yield test_client


def test_create_and_get_user(client):
    headers = {"X-API-Key": "test-api-key"}

    response = client.post(
        "/api/v1/users/",
        json={"name": "Ada", "email": "ada@example.com", "role": "films"},
        headers=headers,
    )
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "ada@example.com"
    assert body["role"] == "films"

    response = client.get("/api/v1/users/", headers=headers)
    assert response.status_code == 200
    items = response.json()["items"]
    assert len(items) == 1


def test_get_ghibli_resource_for_user_role(client):
    headers = {"X-API-Key": "test-api-key"}
    create_response = client.post(
        "/api/v1/users/",
        json={"name": "Grace", "email": "grace@example.com", "role": "people"},
        headers=headers,
    )
    user_id = create_response.json()["id"]

    response = client.get(f"/api/v1/users/{user_id}/ghibli", headers=headers)
    assert response.status_code == 200
    payload = response.json()
    assert payload["role"] == "people"
    assert payload["resource"] == "people"
    assert isinstance(payload["data"], list)


def test_update_and_delete_user(client):
    headers = {"X-API-Key": "test-api-key"}
    create_response = client.post(
        "/api/v1/users/",
        json={"name": "Linus", "email": "linus@example.com", "role": "locations"},
        headers=headers,
    )
    user_id = create_response.json()["id"]

    update_response = client.patch(
        f"/api/v1/users/{user_id}",
        json={"name": "Linus Torvalds"},
        headers=headers,
    )
    assert update_response.status_code == 200
    assert update_response.json()["name"] == "Linus Torvalds"

    delete_response = client.delete(f"/api/v1/users/{user_id}", headers=headers)
    assert delete_response.status_code == 200
    assert delete_response.json()["deleted"] is True
