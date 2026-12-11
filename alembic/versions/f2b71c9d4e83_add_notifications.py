"""Add notifications for teacher requests."""

from alembic import op
import sqlalchemy as sa


revision = "f2b71c9d4e83"
down_revision = "a6e2f41d9b73"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "notifications",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("req_id", sa.Integer(), sa.ForeignKey("teacher_requests.id"), nullable=False),
        sa.Column("recipient_user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=True),
        sa.Column(
            "event_type",
            sa.Enum(
                "request_created",
                "request_approved",
                "request_rejected",
                name="notificationeventtype",
            ),
            nullable=False,
        ),
        sa.Column("read_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_notifications_req_id", "notifications", ["req_id"])
    op.create_index("ix_notifications_recipient_user_id", "notifications", ["recipient_user_id"])


def downgrade() -> None:
    op.drop_index("ix_notifications_recipient_user_id", table_name="notifications")
    op.drop_index("ix_notifications_req_id", table_name="notifications")
    op.drop_table("notifications")
