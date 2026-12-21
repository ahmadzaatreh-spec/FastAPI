from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.dependencies import (
    get_current_user,
    require_admin,
)
from app.core.rate_limiter import user_rate_limit
from app.database import get_db
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryResponse
from app.services.categories import CategoryService


router = APIRouter(
    prefix="/categories",
    tags=["Categories"],
    dependencies=[Depends(get_current_user)]
)


@router.get(
    "",
    response_model=list[str],
    dependencies=[
        Depends(user_rate_limit("categories_read", 120, 60))
    ]
)
def list_categories(db: Session = Depends(get_db)) -> list[str]:
    return CategoryService(db).list_categories()


@router.get(
    "/{category_id}",
    response_model=CategoryResponse,
    dependencies=[
        Depends(user_rate_limit("categories_read", 120, 60))
    ]
)
def get_category(
    category_id: int,
    db: Session = Depends(get_db)
) -> Category:
    return CategoryService(db).get_category(category_id)


@router.post(
    "",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[
        Depends(require_admin),
        Depends(user_rate_limit("categories_write", 30, 60))
    ]
)
def create_category(
    payload: CategoryCreate,
    db: Session = Depends(get_db)
) -> Category:
    return CategoryService(db).create_category(payload)