"""Complete additional storage-tier pricing and Samsung S26 Ultra configurations."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0017"
down_revision = "20261217_0016"
branch_labels = None
depends_on = None

# Exact local listings checked 17 Dec 2026; selling prices are 100,000 UZS lower.
PRICES = [
    ("Apple", "iPhone 16 Pro", 128, 8, 10662500),
    ("Apple", "iPhone 16 Pro", 256, 8, 11216000),
    ("Apple", "iPhone 16 Pro", 512, 8, 16272000),
    ("Apple", "iPhone 16 Pro", 1024, 8, 18899000),
    ("Apple", "iPhone 17", 512, 8, 16670000),
    ("Apple", "iPhone 17 Pro", 512, 12, 18508000),
    ("Apple", "iPhone 17 Pro", 1024, 12, 20958000),
    ("Apple", "iPhone 17 Pro Max", 512, 12, 19120000),
    ("Apple", "iPhone 17 Pro Max", 1024, 12, 23408000),
    ("Apple", "iPhone 17 Pro Max", 2048, 12, 25890000),
    ("Xiaomi", "Redmi 17", 256, 4, 2475000),
    ("Xiaomi", "Redmi Note 17", 256, 6, 2961000),
    ("Xiaomi", "Redmi Note 17", 256, 8, 3257817),
    ("Xiaomi", "Redmi Note 15 Pro", 256, 8, 3399000),
    ("Xiaomi", "Redmi Note 15 Pro", 512, 12, 3999000),
]

def upgrade():
    conn = op.get_bind()
    products = sa.table(
        "products", sa.column("id", sa.Integer),
        sa.column("brand", sa.String), sa.column("model", sa.String),
    )
    variants = sa.table(
        "product_variants", sa.column("product_id", sa.Integer),
        sa.column("color", sa.String), sa.column("storage_gb", sa.Integer),
        sa.column("ram_gb", sa.Integer), sa.column("price_uzs", sa.Numeric(14, 2)),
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

    # Add the available 12/512 GB and 16 GB/1 TB Galaxy S26 Ultra tiers for every listed colour.
    pid = conn.execute(sa.select(products.c.id).where(
        products.c.brand == "Samsung", products.c.model == "Galaxy S26 Ultra"
    )).scalar_one_or_none()
    if pid is not None:
        colors = list(conn.execute(sa.select(variants.c.color).where(
            variants.c.product_id == pid, variants.c.storage_gb == 256
        )).scalars().unique())
        for color in colors:
            for storage, ram, price in [
                (512, 12, 15516000),
                (1024, 16, 17950000),
            ]:
                exists = conn.execute(sa.select(variants.c.product_id).where(
                    variants.c.product_id == pid, variants.c.color == color,
                    variants.c.storage_gb == storage, variants.c.ram_gb == ram,
                )).first()
                if not exists:
                    conn.execute(variants.insert().values(
                        product_id=pid, color=color, storage_gb=storage,
                        ram_gb=ram, price_uzs=price,
                    ))

def downgrade():
    pass
