"""Set every Redmi 17 RAM/storage price from matching local listings."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0018"
down_revision = "20261217_0017"
branch_labels = None
depends_on = None

# Lowest exact local prices found for each Redmi 17 configuration, less 100,000 UZS.
PRICES = [
    (4, 128, 2019000),   # 2,119,000 UZS
    (6, 128, 2649000),   # 2,749,000 UZS
    (4, 256, 2438040),   # 2,538,040 UZS
    (6, 256, 2961000),   # 3,061,000 UZS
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
    pid = conn.execute(sa.select(products.c.id).where(
        products.c.brand == "Xiaomi", products.c.model == "Redmi 17"
    )).scalar_one_or_none()
    if pid is not None:
        for ram, storage, price in PRICES:
            conn.execute(variants.update().where(
                variants.c.product_id == pid,
                variants.c.storage_gb == storage,
                variants.c.ram_gb == ram,
            ).values(price_uzs=price))

def downgrade():
    pass
