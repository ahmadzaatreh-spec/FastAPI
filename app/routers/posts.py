from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models.author import Author
from app.models.category import Category
from app.models.post import Post
from app.schemas.post import PaginatedPostsResponse, PostCreate, PostResponse

router = APIRouter(prefix="/posts", tags=["Posts"])


def to_post_response(post: Post) -> dict:
    return {
        "id": post.id,
        "title": post.title,
        "body": post.body,
        "category": post.category.name,
        "author_id": post.author_id,
        "cover_image": post.cover_image,
        "created_at": post.created_at,
    }


@router.get("", response_model=PaginatedPostsResponse)
def list_posts(
    q: str | None = None,
    category: str | None = None,
    author: int | None = Query(default=None, gt=0),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=6, ge=1, le=100),
    db: Session = Depends(get_db),
) -> dict:
    query = (
        select(Post)
        .options(joinedload(Post.category))
    )

    if q:
        search = f"%{q.strip()}%"
        query = query.where(or_(Post.title.ilike(search), Post.body.ilike(search)))
    if category:
        query = query.where(
            Post.category.has(func.lower(Category.name) == category.strip().lower())
        )
    if author is not None:
        query = query.where(Post.author_id == author)

    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    query = query.order_by(Post.created_at.desc(), Post.id.desc())
    posts = list(
        db.scalars(
            query.offset((page - 1) * page_size).limit(page_size)
        )
    )

    return {
        "items": [to_post_response(post) for post in posts],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.get("/{post_id}", response_model=PostResponse)
def get_post(post_id: int, db: Session = Depends(get_db)) -> dict:
    post = db.scalar(
        select(Post)
        .where(Post.id == post_id)
        .options(joinedload(Post.category))
    )
    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")
    return to_post_response(post)


@router.post("", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
def create_post(payload: PostCreate, db: Session = Depends(get_db)) -> dict:
    author = db.get(Author, payload.author_id)
    if author is None:
        raise HTTPException(status_code=422, detail="Author not found")

    category = db.scalar(
        select(Category).where(
            func.lower(Category.name) == payload.category.strip().lower()
        )
    )
    if category is None:
        raise HTTPException(status_code=422, detail="Category not found")

    post = Post(
        title=payload.title.strip(),
        body=payload.body.strip(),
        author_id=author.id,
        category_id=category.id,
        cover_image=payload.cover_image,
    )
    db.add(post)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=422, detail="Invalid author or category")
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Could not create post")

    db.refresh(post)
    post.category = category
    return to_post_response(post)
