"""Add teacher profile verification."""

from alembic import op
import sqlalchemy as sa

revision = "c3d257dc901b"
down_revision = "bed5802fea40"
branch_labels = None
depends_on = None

OLD_TYPES = ("PUBLISH_COURSE", "EDIT_COURSE", "DELETE_COURSE", "OTHER")
NEW_TYPES = (*OLD_TYPES, "VERIFY_TEACHER")


def upgrade():
    op.add_column("teacher_profiles", sa.Column(
        "is_verified", sa.Boolean(), nullable=False, server_default=sa.false()
    ))
    op.alter_column(
        "teacher_requests", "request_type",
        existing_type=sa.Enum(*OLD_TYPES, name="requesttype"),
        type_=sa.Enum(*NEW_TYPES, name="requesttype"), existing_nullable=False,
    )


def downgrade():
    requests = sa.table("teacher_requests", sa.column("request_type"))
    op.execute(requests.update().where(requests.c.request_type == "VERIFY_TEACHER")
               .values(request_type="OTHER"))
    op.alter_column(
        "teacher_requests", "request_type",
        existing_type=sa.Enum(*NEW_TYPES, name="requesttype"),
        type_=sa.Enum(*OLD_TYPES, name="requesttype"), existing_nullable=False,
    )
    op.drop_column("teacher_profiles", "is_verified")
