from sqlalchemy import text


def test_list_categories_returns_names(client):
    response = client.get("/categories")

    assert response.status_code == 200
    assert response.json() == ["Backend", "Frontend", "Testing"]


def test_get_category(client):
    response = client.get("/categories/1")

    assert response.status_code == 200
    assert response.json() == {"id": 1, "name": "Backend"}


def test_get_missing_category(client):
    response = client.get("/categories/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Category not found"}


def test_get_category_with_invalid_id(client):
    response = client.get("/categories/not-an-id")

    assert response.status_code == 422


def test_create_category_and_persist_it(client, db_session):
    response = client.post("/categories", json={"name": "Databases"})

    assert response.status_code == 201
    assert response.json()["name"] == "Databases"
    assert db_session.scalar(
        text("SELECT count(*) FROM categories WHERE name = 'Databases'")
    ) == 1


def test_duplicate_category_conflicts_without_writing(client, db_session):
    response = client.post("/categories", json={"name": "backend"})

    assert response.status_code == 409
    assert response.json() == {"detail": "Category already exists"}
    assert db_session.scalar(text("SELECT count(*) FROM categories")) == 3


def test_invalid_category_does_not_create_a_row(client, db_session):
    response = client.post("/categories", json={"name": "   "})

    assert response.status_code == 422
    assert db_session.scalar(text("SELECT count(*) FROM categories")) == 3
