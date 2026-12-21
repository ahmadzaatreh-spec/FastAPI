from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.core.dependencies import (
    get_current_user,
    require_admin,
)
from app.core.rate_limiter import user_rate_limit
from app.database import get_db
from app.schemas.post import (
    PaginatedPostsResponse,
    PostCreate,
    PostResponse,
    PostUpdate,
)
from app.services.posts import PostService


router = APIRouter(
    prefix="/posts",
    tags=["Posts"],
    dependencies=[Depends(get_current_user)]
)


@router.get(
    "",
    response_model=PaginatedPostsResponse,
    dependencies=[
        Depends(user_rate_limit("posts_read", 120, 60))
    ]
)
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


@router.get(
    "/{post_id}",
    response_model=PostResponse,
    dependencies=[
        Depends(user_rate_limit("posts_read", 120, 60))
    ]
)
def get_post(
    post_id: int,
    db: Session = Depends(get_db)
) -> dict:

    return PostService(db).get_post(post_id)


@router.post(
    "",
    response_model=PostResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[
        Depends(require_admin),
        Depends(user_rate_limit("posts_write", 30, 60))
    ]
)
def create_post(
    payload: PostCreate,
    db: Session = Depends(get_db)
) -> dict:

    return PostService(db).create_post(payload)


@router.patch(
    "/{post_id}",
    response_model=PostResponse,
    dependencies=[
        Depends(require_admin),
        Depends(user_rate_limit("posts_write", 30, 60))
    ]
)
def update_post(
    post_id: int,
    payload: PostUpdate,
    db: Session = Depends(get_db)
) -> dict:

    return PostService(db).update_post(post_id, payload)


@router.delete(
    "/{post_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[
        Depends(require_admin),
        Depends(user_rate_limit("posts_write", 30, 60))
    ]
)
def delete_post(
    post_id: int,
    db: Session = Depends(get_db)
):

    PostService(db).delete_post(post_id)

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )