"""Keep historical teacher contracts alongside the active contract."""

from alembic import op
import sqlalchemy as sa

revision = "e18c0d42a7fb"
down_revision = "d72a6e0c4b91"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("teacher_payment_profiles", sa.Column("start_at", sa.DateTime(), nullable=True))
    op.add_column("teacher_payment_profiles", sa.Column("end_at", sa.DateTime(), nullable=True))
    op.add_column(
        "teacher_payment_profiles",
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
    )
    profiles = sa.table(
        "teacher_payment_profiles",
        sa.column("start_at", sa.DateTime()),
        sa.column("created_at", sa.DateTime()),
    )
    op.execute(profiles.update().values(start_at=profiles.c.created_at))
    op.alter_column(
        "teacher_payment_profiles", "start_at", existing_type=sa.DateTime(), nullable=False
    )
    op.drop_constraint(
        "uq_teacher_payment_profiles_teacher_id", "teacher_payment_profiles", type_="unique"
    )


def downgrade() -> None:
    op.create_unique_constraint(
        "uq_teacher_payment_profiles_teacher_id", "teacher_payment_profiles", ["teacher_id"]
    )
    op.drop_column("teacher_payment_profiles", "is_active")
    op.drop_column("teacher_payment_profiles", "end_at")
    op.drop_column("teacher_payment_profiles", "start_at")
