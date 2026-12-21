from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.dependencies import (
    get_current_user,
    require_admin,
)
from app.core.rate_limiter import user_rate_limit
from app.database import get_db
from app.models.author import Author
from app.schemas.author import (
    AuthorCreate,
    AuthorResponse,
    AuthorWithPostCount,
)
from app.services.authors import AuthorService


router = APIRouter(
    prefix="/authors",
    tags=["Authors"],
    dependencies=[Depends(get_current_user)]
)


@router.get(
    "",
    response_model=list[AuthorWithPostCount],
    dependencies=[
        Depends(user_rate_limit("authors_read", 120, 60))
    ]
)
def list_authors(db: Session = Depends(get_db)) -> list[dict]:
    return AuthorService(db).list_authors()


@router.get(
    "/{author_id}",
    response_model=AuthorResponse,
    dependencies=[
        Depends(user_rate_limit("authors_read", 120, 60))
    ]
)
def get_author(
    author_id: int,
    db: Session = Depends(get_db)
) -> Author:
    return AuthorService(db).get_author(author_id)


@router.post(
    "",
    response_model=AuthorResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[
        Depends(require_admin),
        Depends(user_rate_limit("authors_write", 30, 60))
    ]
)
def create_author(
    payload: AuthorCreate,
    db: Session = Depends(get_db)
) -> Author:
    return AuthorService(db).create_author(payload)