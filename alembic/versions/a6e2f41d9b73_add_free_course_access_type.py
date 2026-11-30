"""Add a distinct access type for free course enrollment."""

from alembic import op
import sqlalchemy as sa

revision = "a6e2f41d9b73"
down_revision = "c1e904f6a728"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.alter_column(
        "course_access",
        "access_type",
        existing_type=sa.Enum("PURCHASE", "GIFT", "ADMIN", name="accesstype"),
        type_=sa.Enum("PURCHASE", "GIFT", "ADMIN", "FREE", name="accesstype"),
        existing_nullable=False,
    )
    op.execute(
        sa.text(
            "UPDATE course_access SET access_type = 'FREE' "
            "WHERE access_type = '' AND course_id IN "
            "(SELECT id FROM courses WHERE is_free = 1)"
        )
    )


def downgrade() -> None:
    op.alter_column(
        "course_access",
        "access_type",
        existing_type=sa.Enum("PURCHASE", "GIFT", "ADMIN", "FREE", name="accesstype"),
        type_=sa.Enum("PURCHASE", "GIFT", "ADMIN", name="accesstype"),
        existing_nullable=False,
    )
