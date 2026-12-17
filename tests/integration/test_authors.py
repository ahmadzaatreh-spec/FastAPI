from sqlalchemy import text


def test_list_authors(client):
    response = client.get("/authors")

    assert response.status_code == 200
    assert response.json() == [
        {
            "id": 1,
            "name": "Taylor Morgan",
            "role": "Backend engineer",
            "total_posts": 2,
        },
        {
            "id": 2,
            "name": "Alex Kim",
            "role": "Frontend engineer",
            "total_posts": 1,
        },
        {
            "id": 3,
            "name": "Sam Lee",
            "role": "QA engineer",
            "total_posts": 0,
        },
    ]


def test_get_author(client):
    response = client.get("/authors/1")

    assert response.status_code == 200
    assert response.json() == {
        "id": 1,
        "name": "Taylor Morgan",
        "role": "Backend engineer",
    }


def test_get_missing_author(client):
    response = client.get("/authors/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Author not found"}


def test_get_author_with_invalid_id(client):
    response = client.get("/authors/not-an-id")

    assert response.status_code == 422


def test_create_author_and_persist_it(client, db_session):
    response = client.post(
        "/authors",
        json={"name": "Jordan Park", "role": "Developer"},
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Jordan Park"
    assert db_session.scalar(
        text("SELECT count(*) FROM authors WHERE name = 'Jordan Park'")
    ) == 1


def test_invalid_author_does_not_create_a_row(client, db_session):
    response = client.post("/authors", json={"name": "", "role": "Developer"})

    assert response.status_code == 422
    assert db_session.scalar(text("SELECT count(*) FROM authors")) == 3
