from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.author import Author
from app.models.post import Post


class AuthorRepository:
    def __init__(self, db: Session):
        self.db = db

    def list(self):
        statement = (
            select(
                Author.id,
                Author.name,
                Author.role,
                func.count(Post.id).label("total_posts")
            )
            .outerjoin(Post, Author.id == Post.author_id)
            .group_by(Author.id, Author.name, Author.role)
            .order_by(Author.id)
        )

        return self.db.execute(statement).mappings().all()

    def get_by_id(self, author_id: int) -> Author | None:
        return self.db.get(Author, author_id)

    def add(self, author: Author) -> Author:
        self.db.add(author)
        return author