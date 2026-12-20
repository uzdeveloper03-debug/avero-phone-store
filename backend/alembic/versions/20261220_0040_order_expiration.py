"""Add order creation timestamp for one-hour unpaid-order expiration."""
from alembic import op
import sqlalchemy as sa

revision = "20261220_0040"
down_revision = "20261219_0039"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "orders",
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )


def downgrade() -> None:
    op.drop_column("orders", "created_at")
