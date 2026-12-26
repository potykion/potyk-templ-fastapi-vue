from fastapi.testclient import TestClient

from template_api.main import app


def test_items_crud() -> None:
    client = TestClient(app)
    empty = client.get("/api/items")
    assert empty.status_code == 200
    assert empty.json() == {"items": [], "total": 0}

    created = client.post("/api/items", json={"title": "Первая", "notes": "заметка"})
    assert created.status_code == 200
    body = created.json()
    assert body["title"] == "Первая"
    assert body["notes"] == "заметка"
    item_id = body["id"]

    listed = client.get("/api/items")
    assert listed.json()["total"] == 1

    detail = client.get(f"/api/items/{item_id}")
    assert detail.status_code == 200
    assert detail.json()["title"] == "Первая"

    updated = client.patch(f"/api/items/{item_id}", json={"title": "Обновлённая"})
    assert updated.status_code == 200
    assert updated.json()["title"] == "Обновлённая"
    assert updated.json()["notes"] == "заметка"

    cleared = client.patch(f"/api/items/{item_id}", json={"notes": None})
    assert cleared.status_code == 200
    assert cleared.json()["notes"] is None

    missing = client.get("/api/items/999")
    assert missing.status_code == 404

    deleted = client.delete(f"/api/items/{item_id}")
    assert deleted.status_code == 204
    assert client.get("/api/items").json()["total"] == 0


def test_create_item_rejects_blank_title() -> None:
    client = TestClient(app)
    response = client.post("/api/items", json={"title": "   "})
    assert response.status_code == 400
