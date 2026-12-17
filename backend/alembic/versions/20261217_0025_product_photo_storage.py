"""Store uploaded product photos in PostgreSQL and serve them from the API."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0025"
down_revision = "20261217_0024"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "product_photos",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("product_id", sa.Integer(), sa.ForeignKey("products.id", ondelete="CASCADE"), nullable=False),
        sa.Column("mime_type", sa.String(length=32), nullable=False),
        sa.Column("data", sa.LargeBinary(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_product_photos_product_id", "product_photos", ["product_id"])


def downgrade():
    op.drop_index("ix_product_photos_product_id", table_name="product_photos")
    op.drop_table("product_photos")
