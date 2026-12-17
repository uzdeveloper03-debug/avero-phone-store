"""Persist Telegram bot menu links configured from the Mini App admin panel."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0032"
down_revision = "20261217_0031"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "bot_settings",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("key", sa.String(length=80), nullable=False),
        sa.Column("value", sa.Text(), nullable=False, server_default=""),
        sa.UniqueConstraint("key", name="uq_bot_settings_key"),
    )
    op.create_index("ix_bot_settings_key", "bot_settings", ["key"], unique=True)


def downgrade():
    op.drop_index("ix_bot_settings_key", table_name="bot_settings")
    op.drop_table("bot_settings")
