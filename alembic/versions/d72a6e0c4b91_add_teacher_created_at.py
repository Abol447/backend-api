"""Record teacher profile creation time for unbounded revenue history."""

from alembic import op
import sqlalchemy as sa

revision = "d72a6e0c4b91"
down_revision = "f4a9c2d71b30"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("teacher_profiles", sa.Column("created_at", sa.DateTime(), nullable=True))
    teachers = sa.table(
        "teacher_profiles", sa.column("user_id", sa.Integer()),
        sa.column("created_at", sa.DateTime()),
    )
    users = sa.table(
        "users", sa.column("id", sa.Integer()), sa.column("created_at", sa.DateTime()),
    )
    created_at = sa.select(users.c.created_at).where(users.c.id == teachers.c.user_id).scalar_subquery()
    op.execute(teachers.update().values(created_at=created_at))
    op.alter_column(
        "teacher_profiles", "created_at", existing_type=sa.DateTime(), nullable=False
    )


def downgrade() -> None:
    op.drop_column("teacher_profiles", "created_at")
