"""Finish exact local-market price tiers for Xiaomi and HONOR configurations."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0016"
down_revision = "20261217_0015"
branch_labels = None
depends_on = None

# Exact configuration prices from Uzbekistan retailer/comparison listings,
# less 100,000 UZS. All colors sharing the same RAM/storage receive one price.
PRICES = [
    ("Xiaomi", "Redmi 17", 128, 4, 2180000),       # market 2,280,000
    ("Xiaomi", "Redmi 17", 256, 4, 2699000),       # market 2,799,000
    ("Xiaomi", "Redmi Note 17", 256, 6, 2560000),  # market 2,660,000
    ("Xiaomi", "Redmi Note 17", 256, 8, 3257817),  # market 3,357,817
    ("Xiaomi", "Redmi Note 15 Pro", 512, 12, 4499000), # market 4,599,000
    ("HONOR", "X8c", 128, 6, 2199000),             # market 2,299,000
    ("HONOR", "X8c", 128, 8, 2315000),             # market 2,415,000
    ("HONOR", "X8c", 256, 8, 2310000),             # market 2,410,000
]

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
    for brand, model, storage, ram, price in PRICES:
        pid = conn.execute(sa.select(products.c.id).where(
            products.c.brand == brand, products.c.model == model
        )).scalar_one_or_none()
        if pid is not None:
            conn.execute(variants.update().where(
                variants.c.product_id == pid,
                variants.c.storage_gb == storage,
                variants.c.ram_gb == ram,
            ).values(price_uzs=price))

def downgrade():
    pass
