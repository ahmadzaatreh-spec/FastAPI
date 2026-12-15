from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.author import Author


class AuthorRepository:
    def __init__(self, db: Session):
        self.db = db

    def list(self) -> list[Author]:
        return list(self.db.scalars(select(Author).order_by(Author.id)))

    def get_by_id(self, author_id: int) -> Author | None:
        return self.db.get(Author, author_id)

    def add(self, author: Author) -> Author:
        self.db.add(author)
        return author
