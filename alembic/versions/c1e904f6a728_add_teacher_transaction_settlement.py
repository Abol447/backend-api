"""Track whether a teacher transaction has been settled."""

from alembic import op
import sqlalchemy as sa

revision = "c1e904f6a728"
down_revision = "b9f73c5a12e0"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "teacher_transactions",
        sa.Column("is_settled", sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    op.add_column(
        "teacher_transactions",
        sa.Column("settled_at", sa.DateTime(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("teacher_transactions", "settled_at")
    op.drop_column("teacher_transactions", "is_settled")
