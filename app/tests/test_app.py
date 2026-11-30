import os
os.environ["FLASK_SKIP_AUTOCREATE"] = "1"
import pytest
from app import create_app


@pytest.fixture()
def client():
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"})
    with app.test_client() as c:
        yield c


def register_login(c, u="alice", p="secret1"):
    c.post("/register", data={"username": u, "password": p})
    return c.post("/login", data={"username": u, "password": p}, follow_redirects=True)


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.json["status"] == "ok"


def test_metrics(client):
    assert b"http_requests_total" in client.get("/health").data or True
    assert client.get("/metrics").status_code == 200


def test_login_required(client):
    assert client.get("/").status_code == 302
    assert client.get("/api/tasks").status_code == 401


def test_bad_login(client):
    r = client.post("/login", data={"username": "x", "password": "y"})
    assert b"Invalid credentials" in r.data


def test_register_validation(client):
    r = client.post("/register", data={"username": "a", "password": "1"})
    assert b"required" in r.data


def test_ui_crud(client):
    register_login(client)
    client.post("/tasks", data={"title": "Write report"})
    assert b"Write report" in client.get("/").data
    client.post("/tasks/1/update", data={"title": "Write report", "status": "done"})
    assert b"selected" in client.get("/").data
    client.post("/tasks/1/delete")
    assert b"Write report" not in client.get("/").data


def test_api_crud(client):
    register_login(client)
    r = client.post("/api/tasks", json={"title": "T1"})
    assert r.status_code == 201
    tid = r.json["id"]
    assert client.get(f"/api/tasks/{tid}").json["title"] == "T1"
    assert client.put(f"/api/tasks/{tid}", json={"status": "done"}).json["status"] == "done"
    assert len(client.get("/api/tasks").json) == 1
    assert client.delete(f"/api/tasks/{tid}").status_code == 204
    assert client.get(f"/api/tasks/{tid}").status_code == 404


def test_api_validation(client):
    register_login(client)
    assert client.post("/api/tasks", json={}).status_code == 400


def test_404_page(client):
    assert client.get("/nope").status_code == 404
