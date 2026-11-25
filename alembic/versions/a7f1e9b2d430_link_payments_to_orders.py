"""Link new payments to order snapshots while retaining historical cart payments."""

from alembic import op
import sqlalchemy as sa

revision = "a7f1e9b2d430"
down_revision = "c3d257dc901b"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("payments", sa.Column("order_id", sa.Integer(), nullable=True))
    op.create_index("ix_payments_order_id", "payments", ["order_id"])
    op.create_foreign_key("fk_payments_order_id", "payments", "orders", ["order_id"], ["id"])
    op.alter_column("payments", "cart_id", existing_type=sa.Integer(), nullable=True)
    for column in ("original_amount", "discount_amount", "amount"):
        op.alter_column(
            "payments", column, existing_type=sa.DECIMAL(10, 2),
            type_=sa.DECIMAL(18, 2), existing_nullable=False,
        )


def downgrade() -> None:
    for column in ("original_amount", "discount_amount", "amount"):
        op.alter_column(
            "payments", column, existing_type=sa.DECIMAL(18, 2),
            type_=sa.DECIMAL(10, 2), existing_nullable=False,
        )
    op.drop_constraint("fk_payments_order_id", "payments", type_="foreignkey")
    op.drop_index("ix_payments_order_id", table_name="payments")
    op.drop_column("payments", "order_id")
