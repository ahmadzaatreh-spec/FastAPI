from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.post import PaginatedPostsResponse, PostCreate, PostResponse
from app.services.posts import PostService

router = APIRouter(prefix="/posts", tags=["Posts"])


@router.get("", response_model=PaginatedPostsResponse)
def list_posts(
    q: str | None = None,
    category: str | None = None,
    author: int | None = Query(default=None, gt=0),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=6, ge=1, le=100),
    db: Session = Depends(get_db),
) -> dict:
    return PostService(db).list_posts(
        q=q,
        category=category,
        author_id=author,
        page=page,
        page_size=page_size,
    )


@router.get("/{post_id}", response_model=PostResponse)
def get_post(post_id: int, db: Session = Depends(get_db)) -> dict:
    return PostService(db).get_post(post_id)


@router.post("", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
def create_post(payload: PostCreate, db: Session = Depends(get_db)) -> dict:
    return PostService(db).create_post(payload)
