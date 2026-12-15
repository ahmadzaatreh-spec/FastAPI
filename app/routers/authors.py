from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.author import Author
from app.schemas.author import (
    AuthorCreate,
    AuthorResponse,
    AuthorWithPostCount,
)
from app.services.authors import AuthorService

router = APIRouter(prefix="/authors", tags=["Authors"])


@router.get("", response_model=list[AuthorWithPostCount])
def list_authors(db: Session = Depends(get_db)) -> list[dict]:
    return AuthorService(db).list_authors()


@router.get("/{author_id}", response_model=AuthorResponse)
def get_author(author_id: int, db: Session = Depends(get_db)) -> Author:
    return AuthorService(db).get_author(author_id)


@router.post("", response_model=AuthorResponse, status_code=status.HTTP_201_CREATED)
def create_author(payload: AuthorCreate, db: Session = Depends(get_db)) -> Author:
    return AuthorService(db).create_author(payload)