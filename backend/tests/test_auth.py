"""Registration and login."""


def _register(client, email="new@example.com", password="secret123"):
    return client.post(
        "/api/auth/register",
        json={"email": email, "password": password, "name": "New User"},
    )


def test_register_returns_token_and_user(client):
    response = _register(client)

    assert response.status_code == 201
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
    assert body["user"]["email"] == "new@example.com"
    assert body["user"]["is_admin"] is False


def test_register_rejects_duplicate_email_ignoring_case(client):
    _register(client, email="dup@example.com")

    response = _register(client, email="DUP@example.com")

    assert response.status_code == 409
    assert response.json()["detail"] == "Email already registered"


def test_register_rejects_short_password(client):
    response = _register(client, password="123")

    assert response.status_code == 422


def test_login_with_correct_password_returns_token(client):
    _register(client, email="login@example.com")

    response = client.post(
        "/api/auth/login", json={"email": "login@example.com", "password": "secret123"}
    )

    assert response.status_code == 200
    assert response.json()["access_token"]


def test_login_with_wrong_password_is_unauthorized(client):
    _register(client, email="wrong@example.com")

    response = client.post(
        "/api/auth/login", json={"email": "wrong@example.com", "password": "not-it"}
    )

    assert response.status_code == 401


def test_login_with_unknown_email_is_unauthorized(client):
    response = client.post(
        "/api/auth/login", json={"email": "ghost@example.com", "password": "secret123"}
    )

    assert response.status_code == 401


def test_bootstrap_admin_is_seeded_from_environment(client):
    login = client.post(
        "/api/auth/login", json={"email": "admin@example.com", "password": "admin-secret"}
    )
    assert login.json()["user"]["is_admin"] is True
