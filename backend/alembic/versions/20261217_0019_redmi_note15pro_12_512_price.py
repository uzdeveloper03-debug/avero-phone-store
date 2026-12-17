"""Correct Redmi Note 15 Pro 12/512 GB to the exact local market benchmark."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0019"
down_revision = "20261217_0018"
branch_labels = None
depends_on = None

def upgrade():
    conn = op.get_bind()
    products = sa.table(
        "products", sa.column("id", sa.Integer),
        sa.column("brand", sa.String), sa.column("model", sa.String),
    )
    variants = sa.table(
        "product_variants", sa.column("product_id", sa.Integer),
        sa.column("storage_gb", sa.Integer), sa.column("ram_gb", sa.Integer),
        sa.column("price_uzs", sa.Numeric(14, 2)),
    )
    pid = conn.execute(sa.select(products.c.id).where(
        products.c.brand == "Xiaomi", products.c.model == "Redmi Note 15 Pro"
    )).scalar_one_or_none()
    if pid is not None:
        conn.execute(variants.update().where(
            variants.c.product_id == pid,
            variants.c.storage_gb == 512,
            variants.c.ram_gb == 12,
        ).values(price_uzs=3980000))

def downgrade():
    pass
