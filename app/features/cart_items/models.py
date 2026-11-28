from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.features.products.models import Product


class CartItem(Base):
    __tablename__ = "cart_items"

    cart_item_id: Mapped[int] = mapped_column(primary_key=True)

    cart_id: Mapped[int] = mapped_column(ForeignKey("carts.cart_id"))

    product_id: Mapped[int] = mapped_column(ForeignKey("products.product_id"))

    quantity: Mapped[int]

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    product: Mapped["Product"] = relationship()

    __table_args__ = (
        CheckConstraint(
            "quantity > 0",
            name="check_quantity_positive",
        ),
        UniqueConstraint(
            "cart_id",
            "product_id",
            name="uq_cart_product",
        )
    )