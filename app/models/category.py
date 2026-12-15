from sqlalchemy import Index, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)

    __table_args__ = (
        Index("uq_categories_name_lower", func.lower(name), unique=True),
    )

    posts: Mapped[list["Post"]] = relationship(back_populates="category")
