"""Apply per-memory configuration prices from current Uzbekistan listings."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0015"
down_revision = "20261217_0014"
branch_labels = None
depends_on = None

# Each value is the lowest comparable local listing for this exact model/configuration,
# less 100,000 UZS. Where no exact configuration quote was available, it is omitted.
PRICES = [
    ("Apple", "iPhone 14", 128, 6, 5999000),
    ("Apple", "iPhone 14", 256, 6, 10199000),
    ("Apple", "iPhone 15", 128, 6, 6788000),
    ("Apple", "iPhone 15", 256, 6, 11799000),
    ("Apple", "iPhone 15", 512, 6, 15499000),
    ("Apple", "iPhone 16", 128, 8, 9664357),
    ("Apple", "iPhone 16", 256, 8, 10721000),
    ("Apple", "iPhone 16 Pro", 128, 8, 12793959),
    ("Apple", "iPhone 16 Pro Max", 256, 8, 16078000),
    ("Apple", "iPhone 16 Pro Max", 512, 8, 22433133),
    ("Apple", "iPhone 16 Pro Max", 1024, 8, 31196017),
    ("Apple", "iPhone 17", 256, 8, 11874000),
    ("Apple", "iPhone 17 Pro", 256, 12, 15595040),
    ("Apple", "iPhone 17 Pro", 512, 12, 18998000),
    ("Apple", "iPhone 17 Pro", 1024, 12, 20958000),
    ("Apple", "iPhone 17 Pro Max", 256, 12, 16356000),
    ("Apple", "iPhone 17 Pro Max", 512, 12, 22019000),
    ("Samsung", "Galaxy A18", 128, 4, 2415000),
    ("Samsung", "Galaxy A18", 128, 6, 3171000),
    ("Samsung", "Galaxy A18", 256, 8, 4371000),
    ("Samsung", "Galaxy A17", 128, 4, 2249000),
    ("Samsung", "Galaxy A17", 128, 6, 2901000),
    ("Samsung", "Galaxy A17", 256, 8, 3453000),
    ("HONOR", "X9d", 256, 8, 4299000),
    ("HONOR", "X9d", 256, 12, 5137000),
    ("Xiaomi", "Redmi Note 15 Pro", 256, 8, 3240000),
    ("Apple", "iPhone 18 Pro Max", 256, 12, 20199000),
    ("Apple", "iPhone 18 Pro Max", 512, 12, 24265000),
    ("Apple", "iPhone 18 Pro Max", 1024, 12, 30758000),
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

    # Refresh the lower benchmark for iPhone 17 256 GB and the 18 Pro Max 256 GB tier.
    for brand, model, storage, ram, price in [
        ("Apple", "iPhone 17", 256, 8, 11874000),
        ("Apple", "iPhone 18 Pro Max", 256, 12, 20199000),
    ]:
        pid = conn.execute(sa.select(products.c.id).where(
            products.c.brand == brand, products.c.model == model
        )).scalar_one_or_none()
        if pid is not None:
            conn.execute(variants.update().where(
                variants.c.product_id == pid, variants.c.storage_gb == storage,
                variants.c.ram_gb == ram,
            ).values(price_uzs=price))

def downgrade():
    pass
