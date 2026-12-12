"""Shared test setup: a file-backed SQLite database reset before every test."""
import os
import tempfile

# Must run before the app is imported so the engine points at the test database.
_TEST_DB = os.path.join(tempfile.gettempdir(), "event_tickets_test.db").replace("\\", "/")
os.environ["DATABASE_URL"] = f"sqlite:///{_TEST_DB}"
os.environ["ADMIN_EMAIL"] = "admin@example.com"
os.environ["ADMIN_PASSWORD"] = "admin-secret"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402
from helpers import auth_headers, event_payload  # noqa: E402


@pytest.fixture
def client():
    Base.metadata.drop_all(bind=engine)
    with TestClient(app) as test_client:  # runs lifespan: creates tables and seeds admin
        yield test_client


@pytest.fixture
def admin(client):
    """Auth headers for the seeded admin account."""
    response = client.post(
        "/api/auth/login", json={"email": "admin@example.com", "password": "admin-secret"}
    )
    return auth_headers(response.json()["access_token"])


@pytest.fixture
def make_user(client):
    """Factory: registers a new regular user and returns their auth headers."""
    counter = {"n": 0}

    def _make(email: str | None = None) -> dict:
        counter["n"] += 1
        response = client.post(
            "/api/auth/register",
            json={
                "email": email or f"user{counter['n']}@example.com",
                "password": "password123",
                "name": f"User {counter['n']}",
            },
        )
        return auth_headers(response.json()["access_token"])

    return _make


@pytest.fixture
def make_event(client, admin):
    """Factory: creates an event as admin and returns its JSON body."""

    def _make(**overrides) -> dict:
        response = client.post("/api/events", json=event_payload(**overrides), headers=admin)
        assert response.status_code == 201, response.text
        return response.json()

    return _make
