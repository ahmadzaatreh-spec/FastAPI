from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.author import Author
from app.schemas.author import AuthorCreate, AuthorResponse

router = APIRouter(prefix="/authors", tags=["Authors"])


@router.get("", response_model=list[AuthorResponse])
def list_authors(db: Session = Depends(get_db)) -> list[Author]:
    return list(db.scalars(select(Author).order_by(Author.id)))


@router.get("/{author_id}", response_model=AuthorResponse)
def get_author(author_id: int, db: Session = Depends(get_db)) -> Author:
    author = db.get(Author, author_id)
    if author is None:
        raise HTTPException(status_code=404, detail="Author not found")
    return author


@router.post("", response_model=AuthorResponse, status_code=status.HTTP_201_CREATED)
def create_author(payload: AuthorCreate, db: Session = Depends(get_db)) -> Author:
    author = Author(name=payload.name.strip(), role=payload.role.strip())
    db.add(author)
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Could not create author")
    db.refresh(author)
    return author