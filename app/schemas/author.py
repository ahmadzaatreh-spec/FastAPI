from pydantic import BaseModel, ConfigDict, Field, field_validator


class AuthorCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    role: str = Field(min_length=1, max_length=100)

    @field_validator("name", "role")
    @classmethod
    def strip_and_validate(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Value cannot be empty")
        return value


class AuthorResponse(AuthorCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(gt=0)


class AuthorWithPostCount(AuthorResponse):
    total_posts: int = Field(ge=0)