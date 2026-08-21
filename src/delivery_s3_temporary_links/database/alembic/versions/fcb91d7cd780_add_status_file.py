"""add status_file

Revision ID: fcb91d7cd780
Revises: 505fece268a8
Create Date: 2026-08-14 17:35:37.711366

"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "fcb91d7cd780"
down_revision: str | Sequence[str] | None = "505fece268a8"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    status_file_enum = sa.Enum(
        "PENDING",
        "ACTIVE",
        "FAILED",
        "DELETED",
        name="statusfile",
    )
    status_file_enum.create(op.get_bind())

    op.add_column(
        "file",
        sa.Column(
            "status_file",
            status_file_enum,
            nullable=True,
            server_default="ACTIVE",
        ),
    )

    op.execute(
        "UPDATE file SET status_file = 'ACTIVE' WHERE status_file IS NULL"
    )

    op.alter_column(
        "file",
        "status_file",
        nullable=False,
        server_default=None,
    )

    op.drop_column("file", "is_active")
