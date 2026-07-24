"""seed rails

Revision ID: 4a221be09e6f
Revises: fd12e1fccbd6
Create Date: 2026-07-24 11:55:11.203914

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

from app.rails_seed import RAILS

# revision identifiers, used by Alembic.
revision: str = '4a221be09e6f'
down_revision: Union[str, Sequence[str], None] = 'fd12e1fccbd6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# A lightweight table reference, not the ORM model: migrations describe the
# schema as it was at the time they were written, and must keep working even
# after app/models.py changes shape in later migrations.
rails_table = sa.table(
    "rails",
    sa.column("slug", sa.String),
    sa.column("name", sa.String),
    sa.column("kind", sa.String),
)


def upgrade() -> None:
    op.bulk_insert(
        rails_table,
        [{"slug": slug, "name": name, "kind": kind.value} for slug, name, kind in RAILS],
    )


def downgrade() -> None:
    op.execute(rails_table.delete())
