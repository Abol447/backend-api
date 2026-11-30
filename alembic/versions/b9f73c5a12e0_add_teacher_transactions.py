"""Store each teacher's share of a paid order item."""

from alembic import op
import sqlalchemy as sa

revision = "b9f73c5a12e0"
down_revision = "e18c0d42a7fb"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "teacher_transactions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("teacher_id", sa.Integer(), sa.ForeignKey("teacher_profiles.id"), nullable=False),
        sa.Column("course_id", sa.Integer(), sa.ForeignKey("courses.id"), nullable=False),
        sa.Column("order_item_id", sa.Integer(), sa.ForeignKey("order_items.id"), nullable=False),
        sa.Column("payment_id", sa.Integer(), sa.ForeignKey("payments.id"), nullable=False),
        sa.Column("contract_id", sa.Integer(), sa.ForeignKey("teacher_payment_profiles.id"), nullable=False),
        sa.Column("sale_amount", sa.Numeric(18, 2), nullable=False),
        sa.Column("share_percent", sa.Numeric(5, 2), nullable=False),
        sa.Column("teacher_amount", sa.Numeric(18, 2), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("order_item_id", name="uq_teacher_transactions_order_item"),
    )
    op.create_index("ix_teacher_transactions_teacher_id", "teacher_transactions", ["teacher_id"])
    op.create_index("ix_teacher_transactions_course_id", "teacher_transactions", ["course_id"])
    op.create_index("ix_teacher_transactions_payment_id", "teacher_transactions", ["payment_id"])
    op.create_index("ix_teacher_transactions_created_at", "teacher_transactions", ["created_at"])


def downgrade() -> None:
    op.drop_index("ix_teacher_transactions_created_at", table_name="teacher_transactions")
    op.drop_index("ix_teacher_transactions_payment_id", table_name="teacher_transactions")
    op.drop_index("ix_teacher_transactions_course_id", table_name="teacher_transactions")
    op.drop_index("ix_teacher_transactions_teacher_id", table_name="teacher_transactions")
    op.drop_table("teacher_transactions")
