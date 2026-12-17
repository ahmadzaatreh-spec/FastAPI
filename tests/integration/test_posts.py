from sqlalchemy import text


def test_list_posts(client):
    response = client.get("/posts")

    assert response.status_code == 200
    assert response.json()["total"] == 3
    assert [post["id"] for post in response.json()["items"]] == [3, 1, 2]


def test_list_posts_filters_by_search_category_and_author(client):
    response = client.get(
        "/posts",
        params={"q": "database", "category": "backend", "author": 1},
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["items"][0]["id"] == 1


def test_list_posts_searches_title(client):
    response = client.get("/posts", params={"q": "React"})

    assert response.status_code == 200
    assert [post["id"] for post in response.json()["items"]] == [3]


def test_list_posts_category_filter_is_exact(client):
    response = client.get("/posts", params={"category": "Back"})

    assert response.status_code == 200
    assert response.json()["items"] == []


def test_list_posts_paginates(client):
    first_page = client.get("/posts", params={"page": 1, "page_size": 2})
    second_page = client.get("/posts", params={"page": 2, "page_size": 2})

    assert first_page.status_code == 200
    assert [post["id"] for post in first_page.json()["items"]] == [3, 1]
    assert second_page.status_code == 200
    assert [post["id"] for post in second_page.json()["items"]] == [2]


def test_list_posts_rejects_invalid_pagination(client):
    response = client.get("/posts", params={"page": 0})

    assert response.status_code == 422


def test_get_post(client):
    response = client.get("/posts/1")

    assert response.status_code == 200
    assert response.json()["id"] == 1
    assert response.json()["category"] == "Backend"


def test_get_missing_post(client):
    response = client.get("/posts/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Post not found"}


def test_get_post_with_invalid_id(client):
    response = client.get("/posts/not-an-id")

    assert response.status_code == 422


def test_create_post_and_persist_it(client, db_session):
    response = client.post(
        "/posts",
        json={
            "title": "New API post",
            "body": "Post body",
            "category": "Backend",
            "author_id": 1,
        },
    )

    assert response.status_code == 201
    assert response.json()["title"] == "New API post"
    assert db_session.scalar(
        text("SELECT count(*) FROM posts WHERE title = 'New API post'")
    ) == 1


def test_invalid_post_does_not_create_a_row(client, db_session):
    response = client.post("/posts", json={"title": "x"})

    assert response.status_code == 422
    assert db_session.scalar(text("SELECT count(*) FROM posts")) == 3


def test_post_with_missing_author_does_not_create_a_row(client, db_session):
    response = client.post(
        "/posts",
        json={
            "title": "New API post",
            "body": "Post body",
            "category": "Backend",
            "author_id": 999,
        },
    )

    assert response.status_code == 422
    assert response.json() == {"detail": "Author not found"}
    assert db_session.scalar(text("SELECT count(*) FROM posts")) == 3


def test_post_with_missing_category_does_not_create_a_row(client, db_session):
    response = client.post(
        "/posts",
        json={
            "title": "New API post",
            "body": "Post body",
            "category": "Missing",
            "author_id": 1,
        },
    )

    assert response.status_code == 422
    assert response.json() == {"detail": "Category not found"}
    assert db_session.scalar(text("SELECT count(*) FROM posts")) == 3
