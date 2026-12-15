from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.category import Category
from app.repositories.categories import CategoryRepository
from app.schemas.category import CategoryCreate


class CategoryService:
    def __init__(self, db: Session):
        self.repository = CategoryRepository(db)
        self.db = db

    def list_categories(self) -> list[str]:
        return self.repository.list_names()

    def get_category(self, category_id: int) -> Category:
        category = self.repository.get_by_id(category_id)
        if category is None:
            raise HTTPException(status_code=404, detail="Category not found")
        return category

    def create_category(self, payload: CategoryCreate) -> Category:
        name = payload.name.strip()
        if self.repository.get_by_name(name):
            raise HTTPException(status_code=409, detail="Category already exists")

        category = Category(name=name)
        self.repository.add(category)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise HTTPException(status_code=409, detail="Category already exists")
        except Exception:
            self.db.rollback()
            raise HTTPException(status_code=500, detail="Could not create category")
        self.db.refresh(category)
        return category
