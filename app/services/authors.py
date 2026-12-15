from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.author import Author
from app.repositories.authors import AuthorRepository
from app.schemas.author import AuthorCreate


class AuthorService:
    def __init__(self, db: Session):
        self.repository = AuthorRepository(db)
        self.db = db

    def list_authors(self) -> list[dict]:
        return [dict(row) for row in self.repository.list()]

    def get_author(self, author_id: int) -> Author:
        author = self.repository.get_by_id(author_id)
        if author is None:
            raise HTTPException(
                status_code=404,
                detail="Author not found"
            )
        return author

    def create_author(self, payload: AuthorCreate) -> Author:
        author = Author(
            name=payload.name.strip(),
            role=payload.role.strip()
        )
        self.repository.add(author)

        try:
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise HTTPException(
                status_code=500,
                detail="Could not create author"
            )

        self.db.refresh(author)
        return author