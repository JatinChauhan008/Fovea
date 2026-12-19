"""remove accounts

Revision ID: 0003
Revises: 0002

Fovea no longer has a sign-in: one reader owns everything. Documents, places and reading
history from every account move to the oldest account, the other accounts are removed, and
emails and password hashes are deleted. Downgrading can't separate the accounts again.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0003"
down_revision: str | Sequence[str] | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    # Only a document's owner could save a place in it; drop any stray others, which
    # would clash once every place belongs to one reader.
    op.execute(
        "DELETE FROM progress WHERE user_id <> "
        "(SELECT d.user_id FROM documents d WHERE d.id = progress.document_id)"
    )
    for table in ("documents", "progress", "reading_sessions"):
        op.execute(f"UPDATE {table} SET user_id = (SELECT MIN(id) FROM users)")
    keep = op.get_bind().execute(sa.text("SELECT MIN(id) FROM users")).scalar()
    if keep is not None:
        op.get_bind().execute(sa.text("DELETE FROM users WHERE id <> :keep"), {"keep": keep})

    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.drop_index("ix_users_email")
        batch_op.drop_column("email")
        batch_op.drop_column("hashed_password")


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column("email", sa.String(length=255), nullable=False, server_default="")
        )
        batch_op.add_column(
            sa.Column("hashed_password", sa.String(length=255), nullable=False, server_default="")
        )
        batch_op.create_index("ix_users_email", ["email"], unique=True)
