"""Add product-wide percentage discounts."""
from alembic import op
import sqlalchemy as sa

revision = "20261218_0037"
down_revision = "20261217_0036"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "products",
        sa.Column("discount_percent", sa.Integer(), nullable=False, server_default="0"),
    )


def downgrade() -> None:
    op.drop_column("products", "discount_percent")
