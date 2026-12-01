"""change PAYED to PAID in allowed status names

Revision ID: ff683ba49739
Revises: 03704c92d277
Create Date: 2026-12-01 05:52:13.629796

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ff683ba49739'
down_revision: Union[str, Sequence[str], None] = '03704c92d277'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TYPE orderstatus RENAME VALUE 'PAYED' TO 'PAID'")


def downgrade() -> None:
    op.execute("ALTER TYPE orderstatus RENAME VALUE 'PAID' TO 'PAYED'")
