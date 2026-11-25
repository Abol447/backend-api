"""Store order amounts with decimal precision."""

import sqlalchemy as sa
from alembic import op

revision = "bc8fd41d182e"
down_revision = "8c333cbb8610"
branch_labels = None
depends_on = None

AMOUNT_COLUMNS = {
    "orders": ("total_amount",),
    "order_items": ("price", "discount_amount", "final_price"),
}


def upgrade() -> None:
    for table, columns in AMOUNT_COLUMNS.items():
        for column in columns:
            op.alter_column(
                table, column, existing_type=sa.Integer(),
                type_=sa.Numeric(18, 2), existing_nullable=False,
            )


def downgrade() -> None:
    for table, columns in AMOUNT_COLUMNS.items():
        for column in columns:
            op.alter_column(
                table, column, existing_type=sa.Numeric(18, 2),
                type_=sa.Integer(), existing_nullable=False,
            )
