"""add_pause_date_to_vacations

Revision ID: c2d3e4f5a6b7
Revises: 4f99f2813aec
Create Date: 2026-07-31 17:00:00.000000
"""
from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = 'c2d3e4f5a6b7'
down_revision: str | None = '4f99f2813aec'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("ALTER TABLE vacations ADD COLUMN IF NOT EXISTS pause_date DATE")


def downgrade() -> None:
    op.drop_column('vacations', 'pause_date')
