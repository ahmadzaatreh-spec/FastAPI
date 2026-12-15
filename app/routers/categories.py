from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryResponse

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("", response_model=list[str])
def list_categories(db: Session = Depends(get_db)) -> list[str]:
    return list(db.scalars(select(Category.name).order_by(Category.id)))


@router.get("/{category_id}", response_model=CategoryResponse)
def get_category(category_id: int, db: Session = Depends(get_db)) -> Category:
    category = db.get(Category, category_id)
    if category is None:
        raise HTTPException(status_code=404, detail="Category not found")
    return category


@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(payload: CategoryCreate, db: Session = Depends(get_db)) -> Category:
    name = payload.name.strip()
    if db.scalar(
        select(Category).where(func.lower(Category.name) == name.lower())
    ):
        raise HTTPException(status_code=409, detail="Category already exists")

    category = Category(name=name)
    db.add(category)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Category already exists")
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Could not create category")
    db.refresh(category)
    return category