
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.models.category import Category
from app.models.post import Post


class PostRepository:
    def __init__(self, db: Session):
        self.db = db

    def list(
        self,
        q: str | None,
        category: str | None,
        author_id: int | None,
        page: int,
        page_size: int,
    ) -> tuple[list[Post], int]:

        query = select(Post).options(joinedload(Post.category))

        if q:
            search = f"%{q.strip()}%"
            query = query.where(
                or_(Post.title.ilike(search), Post.body.ilike(search))
            )

        if category:
            query = query.where(
                Post.category.has(
                    func.lower(Category.name) == category.strip().lower()
                )
            )

        if author_id is not None:
            query = query.where(Post.author_id == author_id)

        total = (
            self.db.scalar(
                select(func.count()).select_from(query.subquery())
            )
            or 0
        )

        query = query.order_by(
            Post.created_at.desc(),
            Post.id.desc()
        )

        posts = list(
            self.db.scalars(
                query.offset((page - 1) * page_size).limit(page_size)
            )
        )

        return posts, total

    def get_by_id(self, post_id: int) -> Post | None:
        return self.db.scalar(
            select(Post)
            .where(Post.id == post_id)
            .options(joinedload(Post.category))
        )

    def add(self, post: Post) -> Post:
        self.db.add(post)
        return post

    def delete(self, post: Post) -> None:
        self.db.delete(post)
