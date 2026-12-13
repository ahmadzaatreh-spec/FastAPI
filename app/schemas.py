from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field

Category = Literal["CSS", "React", "Testing", "TypeScript", "Performance", "Career"]

# class Author(BaseModel):
#     id: int
#     name: str
#     email: str

class PostCreate(BaseModel):
    title: str = Field(min_length=3, max_length=120)
    body: str = Field(min_length=1)
    category: Category
    author_id: int = Field(gt=0)
    cover_image: str | None = None


class PostRead(PostCreate):
    id: int
    created_at: datetime
    

class PostPage(BaseModel):
    items: list[PostRead]
    total: int
    page: int
    page_size: int