from pathlib import Path

ROOT_PATH = Path(__file__).parent.resolve().parents[2]

from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, func, text, Enum
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.enums import UserRole


class User(Base):
    __tablename__ = "users"

    user_id: Mapped[int] = mapped_column(primary_key=True)

    username: Mapped[str] = mapped_column(unique=True, nullable=False)

    email: Mapped[str] = mapped_column(unique=True, nullable=False)

    password_hash: Mapped[str] = mapped_column(nullable=False)

    role: Mapped[UserRole] = mapped_column(
        Enum(
            UserRole,
            name="userrole",
            values_callable=lambda obj: [e.value for e in obj],
            validate_strings=True,
        ),
        default=UserRole.USER,
        server_default=text("'user'"),
    )
    
    created_at: Mapped[datetime] = mapped_column(
            DateTime(timezone=True),
            server_default=func.now(),
        )
