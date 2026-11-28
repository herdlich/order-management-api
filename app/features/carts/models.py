from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, func, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column
from decimal import Decimal

from app.db.base import Base


class Cart(Base):
    __tablename__ = "carts"

    cart_id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"))

    total_cost: Mapped[Decimal] = mapped_column(nullable=False, default=0, server_default='0')

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "total_cost > 0",
            name="ck_carts_total_cost",
        ),
    )
