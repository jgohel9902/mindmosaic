"""Health + crisis resource smoke tests."""


def test_health_endpoint(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_crisis_resources_public(client):
    r = client.get("/api/insights/crisis-resources")
    assert r.status_code == 200
    assert len(r.json()["resources"]) >= 3
