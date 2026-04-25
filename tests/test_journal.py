"""Tests for /api/journal CRUD."""


def _make_entry(client, content="Had a pretty good day.", mood=7, tags="work,coffee"):
    return client.post(
        "/api/journal",
        json={"content": content, "mood_score": mood, "tags": tags},
    )


def test_create_entry_runs_sentiment(auth_client):
    r = _make_entry(auth_client, "I feel so happy and grateful today!", mood=9)
    assert r.status_code == 201
    body = r.json()
    assert body["mood_score"] == 9
    assert body["sentiment_compound"] > 0  # positive sentiment
    assert body["sentiment_positive"] > 0


def test_create_entry_negative_sentiment(auth_client):
    r = _make_entry(auth_client, "Everything is terrible and awful.", mood=2)
    assert r.status_code == 201
    assert r.json()["sentiment_compound"] < 0


def test_create_entry_invalid_mood_rejected(auth_client):
    r = _make_entry(auth_client, "Fine.", mood=99)
    assert r.status_code == 422


def test_list_returns_only_own_entries(client):
    # Alice writes
    client.post("/api/auth/register", json={"email": "alice@t.com", "password": "password123"})
    a_token = client.post("/api/auth/login", json={"email": "alice@t.com", "password": "password123"}).json()["access_token"]
    client.post("/api/journal", json={"content": "alice entry", "mood_score": 5, "tags": ""}, headers={"Authorization": f"Bearer {a_token}"})

    # Bob writes
    client.post("/api/auth/register", json={"email": "bob@t.com", "password": "password123"})
    b_token = client.post("/api/auth/login", json={"email": "bob@t.com", "password": "password123"}).json()["access_token"]

    r = client.get("/api/journal", headers={"Authorization": f"Bearer {b_token}"})
    assert r.status_code == 200
    assert r.json() == []  # Bob sees nothing of Alice's


def test_get_and_delete_entry(auth_client):
    eid = _make_entry(auth_client).json()["id"]
    assert auth_client.get(f"/api/journal/{eid}").status_code == 200
    assert auth_client.delete(f"/api/journal/{eid}").status_code == 204
    assert auth_client.get(f"/api/journal/{eid}").status_code == 404


def test_crisis_flag_set_when_language_present(auth_client):
    r = _make_entry(auth_client, "I want to die, I can't do this anymore.", mood=1)
    assert r.status_code == 201
    assert r.json()["crisis_flag"] == 1


def test_no_crisis_flag_on_normal_text(auth_client):
    r = _make_entry(auth_client, "Tired but okay today.", mood=5)
    assert r.json()["crisis_flag"] == 0
