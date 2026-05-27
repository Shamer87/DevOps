from fastapi.testclient import TestClient

from app.main import app, get_note_repository
from tests.fakes import FakeNoteRepository


def build_client() -> TestClient:
    fake_repository = FakeNoteRepository()
    app.dependency_overrides[get_note_repository] = lambda: fake_repository
    return TestClient(app)


def test_create_and_list_notes() -> None:
    client = build_client()

    response = client.post(
        "/notes",
        json={"title": "DevOps Lab", "content": "Docker Compose with MongoDB"},
    )

    assert response.status_code == 201
    created = response.json()
    assert created["title"] == "DevOps Lab"
    assert created["content"] == "Docker Compose with MongoDB"

    response = client.get("/notes")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_update_note() -> None:
    client = build_client()
    note = client.post("/notes", json={"title": "Old", "content": "Text"}).json()

    response = client.patch(f"/notes/{note['id']}", json={"title": "New"})

    assert response.status_code == 200
    assert response.json()["title"] == "New"
    assert response.json()["content"] == "Text"


def test_delete_note() -> None:
    client = build_client()
    note = client.post("/notes", json={"title": "Temporary", "content": "Remove me"}).json()

    response = client.delete(f"/notes/{note['id']}")

    assert response.status_code == 204
    assert client.get(f"/notes/{note['id']}").status_code == 404


def test_unknown_note_returns_404() -> None:
    client = build_client()

    response = client.get("/notes/not-found")

    assert response.status_code == 404
