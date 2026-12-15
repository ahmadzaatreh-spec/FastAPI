import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.author import Author
from app.models.category import Category
from app.models.post import Post


MOCK_DATA_FILE = Path(
    os.environ.get(
        "MOCK_DATA_FILE",
        Path(__file__).resolve().parent.parent / "mock-data.json",
    )
)


def parse_created_at(value: str) -> datetime:
    created_at = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if created_at.tzinfo is None or created_at.utcoffset() is None:
        raise ValueError("Post createdAt values must include a timezone")
    return created_at


def load_mock_data() -> dict[str, Any]:
    with MOCK_DATA_FILE.open(encoding="utf-8") as file:
        data = json.load(file)

    required_keys = {"authors", "categories", "posts"}
    if not isinstance(data, dict) or not required_keys.issubset(data):
        raise ValueError("Mock data must contain authors, categories, and posts")

    authors = data["authors"]
    categories = data["categories"]
    posts = data["posts"]
    if not all(isinstance(value, list) for value in (authors, categories, posts)):
        raise ValueError("Authors, categories, and posts must be lists")

    author_ids = [author["id"] for author in authors]
    category_names = [category.casefold() for category in categories]
    post_ids = [post["id"] for post in posts]
    if len(author_ids) != len(set(author_ids)):
        raise ValueError("Mock data contains duplicate author IDs")
    if len(category_names) != len(set(category_names)):
        raise ValueError("Mock data contains duplicate category names")
    if len(post_ids) != len(set(post_ids)):
        raise ValueError("Mock data contains duplicate post IDs")

    for post in posts:
        if post["authorId"] not in author_ids:
            raise ValueError(f"Post {post['id']} references an unknown author")
        if post["category"].casefold() not in category_names:
            raise ValueError(f"Post {post['id']} references an unknown category")
        parse_created_at(post["createdAt"])

    return data


def database_is_empty(db: Session) -> bool:
    for model in (Author, Category, Post):
        if db.scalar(select(model.id).limit(1)) is not None:
            return False
    return True


def synchronize_sequences(db: Session) -> None:
    for table_name in ("authors", "categories", "posts"):
        db.execute(
            text(
                f"SELECT setval("
                f"pg_get_serial_sequence('{table_name}', 'id'), "
                f"COALESCE((SELECT MAX(id) FROM {table_name}), 1), "
                f"EXISTS(SELECT 1 FROM {table_name}))"
            )
        )


def seed() -> None:
    data = load_mock_data()

    with SessionLocal.begin() as db:
        if not database_is_empty(db):
            print("Database is not empty; seed skipped.")
            return

        authors = [
            Author(id=item["id"], name=item["name"], role=item["role"])
            for item in data["authors"]
        ]
        categories = [
            Category(name=name)
            for name in data["categories"]
        ]
        db.add_all(authors)
        db.add_all(categories)
        db.flush()

        authors_by_id = {author.id: author for author in authors}
        categories_by_name = {
            category.name.casefold(): category for category in categories
        }
        posts = [
            Post(
                id=item["id"],
                title=item["title"],
                body=item["body"],
                author_id=authors_by_id[item["authorId"]].id,
                category_id=categories_by_name[item["category"].casefold()].id,
                cover_image=item.get("coverImage"),
                created_at=parse_created_at(item["createdAt"]),
            )
            for item in data["posts"]
        ]
        db.add_all(posts)
        db.flush()
        synchronize_sequences(db)

    print(
        f"Seed complete: {len(authors)} authors, "
        f"{len(categories)} categories, {len(posts)} posts."
    )


if __name__ == "__main__":
    seed()
