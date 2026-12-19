"""Guest preferences per owner.

Revision ID: 20251219_0002
Revises: 20251219_0001
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20251219_0002"
down_revision: Union[str, None] = "20251219_0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "guest_preferences",
        sa.Column("owner_id", sa.String(length=128), primary_key=True),
        sa.Column("locale", sa.String(length=8), nullable=False, server_default="tr"),
        sa.Column("theme", sa.String(length=16), nullable=False, server_default="dark"),
        sa.Column("units", sa.String(length=16), nullable=False, server_default="metric"),
        sa.Column("display_name", sa.String(length=64), nullable=True),
    )


def downgrade() -> None:
    op.drop_table("guest_preferences")