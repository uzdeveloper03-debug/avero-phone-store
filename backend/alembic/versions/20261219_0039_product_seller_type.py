"""Distinguish AVERO-owned and user-listed products."""
from alembic import op
import sqlalchemy as sa
revision = "20261219_0039"
down_revision = "20261218_0038"
branch_labels = None
depends_on = None
def upgrade() -> None:
    op.add_column("products", sa.Column("seller_type", sa.String(length=16), nullable=False, server_default="store"))
    op.create_index("ix_products_seller_type", "products", ["seller_type"], unique=False)
def downgrade() -> None:
    op.drop_index("ix_products_seller_type", table_name="products")
    op.drop_column("products", "seller_type")
