"""Store the Telegram bot welcome banner in PostgreSQL."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0027"
down_revision = "20261217_0026"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "bot_assets",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=80), nullable=False),
        sa.Column("mime_type", sa.String(length=32), nullable=False),
        sa.Column("data", sa.LargeBinary(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("name", name="uq_bot_assets_name"),
    )
    op.create_index("ix_bot_assets_name", "bot_assets", ["name"], unique=True)


def downgrade():
    op.drop_index("ix_bot_assets_name", table_name="bot_assets")
    op.drop_table("bot_assets")
