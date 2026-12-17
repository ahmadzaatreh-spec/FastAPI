import os
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker
from testcontainers.community.postgres import PostgresContainer


@pytest.fixture(scope="session")
def postgres_container():
    with PostgresContainer("postgres:16-alpine") as container:
        url = make_url(container.get_connection_url(driver="psycopg"))
        keys = (
            "POSTGRES_USER",
            "POSTGRES_PASSWORD",
            "POSTGRES_HOST",
            "POSTGRES_PORT",
            "POSTGRES_DB",
        )
        previous = {key: os.environ.get(key) for key in keys}
        os.environ.update(
            {
                "POSTGRES_USER": url.username,
                "POSTGRES_PASSWORD": url.password,
                "POSTGRES_HOST": url.host,
                "POSTGRES_PORT": str(url.port),
                "POSTGRES_DB": url.database,
            }
        )
        try:
            yield container
        finally:
            for key, value in previous.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value


@pytest.fixture(scope="session")
def test_engine(postgres_container):
    from app.database import engine
    from app.models import Base

    try:
        Base.metadata.create_all(bind=engine)
        yield engine
    finally:
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture(scope="session")
def test_session_factory(test_engine):
    return sessionmaker(
        bind=test_engine,
        autoflush=False,
        expire_on_commit=False,
    )


@pytest.fixture(autouse=True)
def seed_database(test_engine, test_session_factory):
    from app.models import Author, Category, Post

    with test_engine.begin() as connection:
        connection.execute(
            text(
                "TRUNCATE TABLE posts, authors, categories "
                "RESTART IDENTITY CASCADE"
            )
        )

    with test_session_factory() as session:
        authors = [
            Author(name="Taylor Morgan", role="Backend engineer"),
            Author(name="Alex Kim", role="Frontend engineer"),
            Author(name="Sam Lee", role="QA engineer"),
        ]
        categories = [
            Category(name="Backend"),
            Category(name="Frontend"),
            Category(name="Testing"),
        ]
        session.add_all(authors + categories)
        session.flush()
        session.add_all(
            [
                Post(
                    title="FastAPI integration tests",
                    body="PostgreSQL database integration",
                    author_id=authors[0].id,
                    category_id=categories[0].id,
                    created_at=datetime(2025, 1, 2, tzinfo=timezone.utc),
                ),
                Post(
                    title="PostgreSQL index guide",
                    body="SQL query plans",
                    author_id=authors[0].id,
                    category_id=categories[0].id,
                    created_at=datetime(2025, 1, 1, tzinfo=timezone.utc),
                ),
                Post(
                    title="React forms",
                    body="Frontend validation",
                    author_id=authors[1].id,
                    category_id=categories[1].id,
                    created_at=datetime(2025, 1, 3, tzinfo=timezone.utc),
                ),
            ]
        )
        session.commit()

    yield

    with test_engine.begin() as connection:
        connection.execute(
            text(
                "TRUNCATE TABLE posts, authors, categories "
                "RESTART IDENTITY CASCADE"
            )
        )


@pytest.fixture
def db_session(test_session_factory):
    with test_session_factory() as session:
        yield session


@pytest.fixture
def client(test_session_factory):
    from app.database import get_db
    from app.main import app

    original_overrides = app.dependency_overrides.copy()

    def override_get_db():
        with test_session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(original_overrides)
