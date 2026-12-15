from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.post import Post
from app.repositories.authors import AuthorRepository
from app.repositories.categories import CategoryRepository
from app.repositories.posts import PostRepository
from app.schemas.post import PostCreate


class PostService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = PostRepository(db)
        self.author_repository = AuthorRepository(db)
        self.category_repository = CategoryRepository(db)

    def list_posts(
        self,
        q: str | None,
        category: str | None,
        author_id: int | None,
        page: int,
        page_size: int,
    ) -> dict:
        posts, total = self.repository.list(
            q=q,
            category=category,
            author_id=author_id,
            page=page,
            page_size=page_size,
        )
        return {
            "items": [self.to_response(post) for post in posts],
            "total": total,
            "page": page,
            "page_size": page_size,
        }

    def get_post(self, post_id: int) -> dict:
        post = self.repository.get_by_id(post_id)
        if post is None:
            raise HTTPException(status_code=404, detail="Post not found")
        return self.to_response(post)

    def create_post(self, payload: PostCreate) -> dict:
        author = self.author_repository.get_by_id(payload.author_id)
        if author is None:
            raise HTTPException(status_code=422, detail="Author not found")

        category = self.category_repository.get_by_name(payload.category)
        if category is None:
            raise HTTPException(status_code=422, detail="Category not found")

        post = Post(
            title=payload.title.strip(),
            body=payload.body.strip(),
            author_id=author.id,
            category_id=category.id,
            cover_image=payload.cover_image,
        )
        self.repository.add(post)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise HTTPException(status_code=422, detail="Invalid author or category")
        except Exception:
            self.db.rollback()
            raise HTTPException(status_code=500, detail="Could not create post")

        self.db.refresh(post)
        post.category = category
        return self.to_response(post)

    @staticmethod
    def to_response(post: Post) -> dict:
        return {
            "id": post.id,
            "title": post.title,
            "body": post.body,
            "category": post.category.name,
            "author_id": post.author_id,
            "cover_image": post.cover_image,
            "created_at": post.created_at,
        }
