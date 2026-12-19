"""Exercise favorites per guest owner.

Revision ID: 20251219_0003
Revises: 20251219_0002
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20251219_0003"
down_revision: Union[str, None] = "20251219_0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "exercise_favorites",
        sa.Column("owner_id", sa.String(length=128), nullable=False),
        sa.Column("exercise_id", sa.String(length=64), nullable=False),
        sa.PrimaryKeyConstraint("owner_id", "exercise_id"),
    )


def downgrade() -> None:
    op.drop_table("exercise_favorites")