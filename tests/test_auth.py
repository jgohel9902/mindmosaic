"""Tests for /api/auth."""


def test_register_creates_user(client):
    r = client.post(
        "/api/auth/register",
        json={"email": "bob@test.com", "password": "password123", "display_name": "Bob"},
    )
    assert r.status_code == 201
    body = r.json()
    assert body["email"] == "bob@test.com"
    assert "id" in body
    assert "hashed_password" not in body


def test_register_duplicate_email_rejected(client):
    payload = {"email": "dup@test.com", "password": "password123"}
    assert client.post("/api/auth/register", json=payload).status_code == 201
    r = client.post("/api/auth/register", json=payload)
    assert r.status_code == 409


def test_register_short_password_rejected(client):
    r = client.post(
        "/api/auth/register",
        json={"email": "short@test.com", "password": "abc"},
    )
    assert r.status_code == 422


def test_login_returns_token(client):
    client.post(
        "/api/auth/register",
        json={"email": "carol@test.com", "password": "password123"},
    )
    r = client.post(
        "/api/auth/login",
        json={"email": "carol@test.com", "password": "password123"},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["token_type"] == "bearer"
    assert len(body["access_token"]) > 20


def test_login_wrong_password_rejected(client):
    client.post(
        "/api/auth/register",
        json={"email": "dave@test.com", "password": "password123"},
    )
    r = client.post(
        "/api/auth/login",
        json={"email": "dave@test.com", "password": "WRONG"},
    )
    assert r.status_code == 401


def test_protected_route_requires_token(client):
    r = client.get("/api/journal")
    assert r.status_code == 401
