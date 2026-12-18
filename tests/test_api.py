from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    assert client.get("/health").json() == {"status": "ok"}

def test_create_and_get():
    r = client.post("/tasks", json={"title": "demo"})
    assert r.status_code == 201
    assert client.get(f"/tasks/{r.json()['id']}").status_code == 200

def test_not_found():
    assert client.get("/tasks/9999").status_code == 404

def test_metrics():
    assert client.get("/metrics").status_code == 200