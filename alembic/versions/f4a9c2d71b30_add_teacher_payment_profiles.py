"""Add one payment profile per teacher."""

from alembic import op
import sqlalchemy as sa

revision = "f4a9c2d71b30"
down_revision = "a7f1e9b2d430"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "teacher_payment_profiles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("teacher_id", sa.Integer(), nullable=False),
        sa.Column("revenue_share_percent", sa.Numeric(5, 2), nullable=True),
        sa.Column("account_holder_name", sa.String(255), nullable=False),
        sa.Column("sheba_number", sa.String(26), nullable=False),
        sa.Column("card_number", sa.String(16), nullable=True),
        sa.Column("postal_code", sa.String(10), nullable=False),
        sa.Column("address", sa.Text(), nullable=False),
        sa.Column("payment_details_verified_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["teacher_id"], ["teacher_profiles.id"]),
        sa.UniqueConstraint("teacher_id", name="uq_teacher_payment_profiles_teacher_id"),
        sa.CheckConstraint(
            "revenue_share_percent IS NULL OR "
            "(revenue_share_percent >= 0 AND revenue_share_percent <= 100)",
            name="ck_teacher_payment_profiles_share_range",
        ),
    )
    op.create_index(
        "ix_teacher_payment_profiles_teacher_id", "teacher_payment_profiles", ["teacher_id"]
    )


def downgrade() -> None:
    op.drop_index("ix_teacher_payment_profiles_teacher_id", table_name="teacher_payment_profiles")
    op.drop_table("teacher_payment_profiles")
