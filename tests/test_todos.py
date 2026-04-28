import pytest
from fastapi.testclient import TestClient

import app.database as db_module
from app.main import app


@pytest.fixture(autouse=True)
def isolated_db(tmp_path, monkeypatch):
    """Each test gets its own fresh SQLite file."""
    monkeypatch.setattr(db_module, "DB_PATH", str(tmp_path / "test.db"))
    db_module.init_db()
    yield


@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture()
def sample_todo(client):
    resp = client.post("/api/todos/", json={"title": "Buy milk", "description": "2% please"})
    assert resp.status_code == 201
    return resp.json()


# ── POST /api/todos ───────────────────────────────────────────────────────────

def test_create_todo_returns_201(client):
    resp = client.post("/api/todos/", json={"title": "Hello"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "Hello"
    assert data["status"] == "pending"
    assert data["description"] is None
    assert "id" in data


def test_create_todo_with_description(client):
    resp = client.post("/api/todos/", json={"title": "Read", "description": "A good book"})
    assert resp.status_code == 201
    assert resp.json()["description"] == "A good book"


def test_create_todo_blank_title_returns_422(client):
    resp = client.post("/api/todos/", json={"title": "   "})
    assert resp.status_code == 422


def test_create_todo_missing_title_returns_422(client):
    resp = client.post("/api/todos/", json={"description": "no title here"})
    assert resp.status_code == 422


# ── GET /api/todos ────────────────────────────────────────────────────────────

def test_list_todos_empty(client):
    resp = client.get("/api/todos/")
    assert resp.status_code == 200
    assert resp.json() == []


def test_list_todos_returns_all(client, sample_todo):
    client.post("/api/todos/", json={"title": "Second"})
    resp = client.get("/api/todos/")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_list_todos_filter_pending(client, sample_todo):
    client.patch(f"/api/todos/{sample_todo['id']}", json={"status": "done"})
    client.post("/api/todos/", json={"title": "Still pending"})
    resp = client.get("/api/todos/?status=pending")
    assert resp.status_code == 200
    assert all(t["status"] == "pending" for t in resp.json())


def test_list_todos_filter_done(client, sample_todo):
    client.patch(f"/api/todos/{sample_todo['id']}", json={"status": "done"})
    resp = client.get("/api/todos/?status=done")
    assert resp.status_code == 200
    assert len(resp.json()) == 1
    assert resp.json()[0]["status"] == "done"


def test_list_todos_filter_invalid_status_returns_422(client):
    resp = client.get("/api/todos/?status=invalid")
    assert resp.status_code == 422


# ── GET /api/todos/{id} ───────────────────────────────────────────────────────

def test_get_todo_returns_correct_item(client, sample_todo):
    resp = client.get(f"/api/todos/{sample_todo['id']}")
    assert resp.status_code == 200
    assert resp.json()["title"] == "Buy milk"


def test_get_todo_not_found_returns_404(client):
    resp = client.get("/api/todos/999")
    assert resp.status_code == 404
    assert "999" in resp.json()["detail"]


# ── PATCH /api/todos/{id} ─────────────────────────────────────────────────────

def test_patch_todo_title(client, sample_todo):
    resp = client.patch(f"/api/todos/{sample_todo['id']}", json={"title": "Buy oat milk"})
    assert resp.status_code == 200
    assert resp.json()["title"] == "Buy oat milk"
    assert resp.json()["description"] == "2% please"


def test_patch_todo_status_to_done(client, sample_todo):
    resp = client.patch(f"/api/todos/{sample_todo['id']}", json={"status": "done"})
    assert resp.status_code == 200
    assert resp.json()["status"] == "done"


def test_patch_todo_description(client, sample_todo):
    resp = client.patch(f"/api/todos/{sample_todo['id']}", json={"description": "Updated desc"})
    assert resp.status_code == 200
    assert resp.json()["description"] == "Updated desc"


def test_patch_todo_not_found_returns_404(client):
    resp = client.patch("/api/todos/999", json={"title": "Ghost"})
    assert resp.status_code == 404


def test_patch_todo_invalid_status_returns_422(client, sample_todo):
    resp = client.patch(f"/api/todos/{sample_todo['id']}", json={"status": "maybe"})
    assert resp.status_code == 422


# ── DELETE /api/todos/{id} ────────────────────────────────────────────────────

def test_delete_todo_returns_204(client, sample_todo):
    resp = client.delete(f"/api/todos/{sample_todo['id']}")
    assert resp.status_code == 204


def test_delete_todo_removes_item(client, sample_todo):
    client.delete(f"/api/todos/{sample_todo['id']}")
    resp = client.get(f"/api/todos/{sample_todo['id']}")
    assert resp.status_code == 404


def test_delete_todo_not_found_returns_404(client):
    resp = client.delete("/api/todos/999")
    assert resp.status_code == 404
