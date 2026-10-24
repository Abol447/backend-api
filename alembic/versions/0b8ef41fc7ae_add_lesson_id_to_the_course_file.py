"""add lesson_id to the course_file

Revision ID: 0b8ef41fc7ae
Revises: 0e81acbf7c64
Create Date: 2026-09-01 19:46:22.121088
"""

from typing import Sequence, Union

from alembic import op

revision: str = "0b8ef41fc7ae"
down_revision: Union[str, Sequence[str], None] = "0e81acbf7c64"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_foreign_key(
        "fk_course_files_lesson_id",
        "course_files",
        "lessons",
        ["lesson_id"],
        ["id"],
    )


def downgrade() -> None:
    op.drop_constraint(
        "fk_course_files_lesson_id",
        "course_files",
        type_="foreignkey",
    )
