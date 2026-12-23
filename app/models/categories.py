from app.database import Base
from sqlalchemy import Boolean, Integer, String, ForeignKey
from sqlalchemy.orm import mapped_column, Mapped, relationship

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.products import Product


class Category(Base):
    __tablename__ = 'categories'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    parent_id: Mapped[int | None] = mapped_column(Integer, ForeignKey('categories.id'))
    products: Mapped[list['Product']] = relationship('Product', back_populates='category', cascade='all, delete-orphan')

    parent: Mapped['Category | None'] = relationship('Category', back_populates='children', remote_side='Category.id')
    children: Mapped[list['Category']] = relationship('Category', back_populates='parent')
