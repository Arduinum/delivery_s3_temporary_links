"""Fix FileProjects

Revision ID: a6cd57c6486b
Revises: 2736f19741da
Create Date: 2026-09-01 12:48:51.109418

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "a6cd57c6486b"
down_revision: str | Sequence[str] | None = "2736f19741da"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("""
        CREATE SEQUENCE public.file_project_id_seq
        OWNED BY public.file_project.id
    """)

    op.execute("""
        ALTER TABLE public.file_project
        ALTER COLUMN id
        SET DEFAULT nextval('public.file_project_id_seq')
    """)


def downgrade() -> None:
    op.execute("""
        ALTER TABLE public.file_project
        ALTER COLUMN id
        DROP DEFAULT
    """)

    op.execute("""
        DROP SEQUENCE public.file_project_id_seq
    """)
