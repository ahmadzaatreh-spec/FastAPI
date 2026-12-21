
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class PostCreate(BaseModel):
    title: str = Field(min_length=3, max_length=120)
    body: str = Field(min_length=1)
    category: str = Field(min_length=1, max_length=100)
    author_id: int = Field(gt=0)
    cover_image: str | None = Field(default=None, max_length=2048)

    @field_validator("title", "body", "category", mode="before")
    @classmethod
    def strip_and_validate(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value


class PostUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(
        default=None, min_length=3, max_length=120
    )
    body: str | None = Field(default=None, min_length=1)
    category: str | None = Field(
        default=None, min_length=1, max_length=100
    )
    author_id: int | None = Field(default=None, gt=0)
    cover_image: str | None = Field(
        default=None, max_length=2048
    )

    @field_validator("title", "body", "category", mode="before")
    @classmethod
    def strip_values(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value


class PostResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(gt=0)
    title: str = Field(min_length=3, max_length=120)
    body: str = Field(min_length=1)
    category: str = Field(min_length=1, max_length=100)
    author_id: int = Field(gt=0)
    cover_image: str | None = None
    created_at: datetime


class PaginatedPostsResponse(BaseModel):
    items: list[PostResponse]
    total: int = Field(ge=0)
    page: int = Field(ge=1)
    page_size: int = Field(ge=1, le=100)
