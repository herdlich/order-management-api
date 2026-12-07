"""add enum for user role and new roles

Revision ID: 9f5c031036e5
Revises: ff683ba49739
Create Date: 2026-12-07 16:03:40.370345

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = '9f5c031036e5'
down_revision: Union[str, Sequence[str], None] = 'ff683ba49739'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint("check_valid_user_roles", "users", type_="check")

    userrole_enum = postgresql.ENUM(
        'user', 'admin', 'order_manager', 'product_manager',
        name="userrole",
    )

    userrole_enum.create(op.get_bind(), checkfirst=True)

    op.alter_column(
                'users', 'role',
                existing_type=sa.VARCHAR(),
                type_=userrole_enum,
                existing_nullable=False,
                postgresql_using="role::userrole"
            )


def downgrade() -> None:
    op.alter_column(
                'users', 'role',
                existing_type=postgresql.ENUM(
                'user', 'admin', 'order_manager', 'product_manager',
                name="userrole",
                ),
                type_=sa.VARCHAR(),
                existing_nullable=False,
                postgresql_using="role::varchar"
            )

    postgresql.ENUM(name='userrole').drop(op.get_bind(), checkfirst=True)

    op.create_check_constraint(
        "check_valid_user_roles",
        "users",
        "role IN ('user', 'admin')"
    )
