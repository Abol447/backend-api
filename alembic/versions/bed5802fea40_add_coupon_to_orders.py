"""Record the applied coupon on orders."""

from alembic import op
import sqlalchemy as sa

revision = "bed5802fea40"
down_revision = "bc8fd41d182e"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("orders", sa.Column("coupon_id", sa.Integer(), nullable=True))
    op.add_column(
        "orders",
        sa.Column("coupon_discount_amount", sa.Numeric(18, 2), server_default="0", nullable=False),
    )
    op.create_foreign_key("fk_orders_coupon_id", "orders", "coupons", ["coupon_id"], ["id"])


def downgrade() -> None:
    op.drop_constraint("fk_orders_coupon_id", "orders", type_="foreignkey")
    op.drop_column("orders", "coupon_discount_amount")
    op.drop_column("orders", "coupon_id")
