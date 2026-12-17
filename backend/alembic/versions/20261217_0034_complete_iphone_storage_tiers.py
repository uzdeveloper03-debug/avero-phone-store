"""Backfill every configured Apple storage tier for products already in the catalog.

The catalog seed migrations define indicative UZS prices for each tier. This
migration is idempotent and preserves existing variant IDs, prices and orders.
"""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0034"
down_revision = "20261217_0033"
branch_labels = None
depends_on = None

# (model, storage_gb, ram_gb, indicative_price_uzs)
# The extra 512 GB tiers for iPhone 15/16 use indicative increments and
# should be confirmed by the shop owner before treating them as final prices.
TIERS = {
    "iPhone 18 Pro Max": [
        (256, 12, 21799000), (512, 12, 23599000),
        (1024, 12, 26499000), (2048, 12, 30499000),
    ],
    "iPhone 18 Pro": [
        (256, 12, 18599000), (512, 12, 20999000),
        (1024, 12, 23999000), (2048, 12, 27999000),
    ],
    "iPhone 17 Pro Max": [
        (256, 12, 16456000), (512, 12, 19402000),
        (1024, 12, 22456000), (2048, 12, 25456000),
    ],
    "iPhone 17 Pro": [
        (256, 12, 16199000), (512, 12, 18492000), (1024, 12, 21199000),
    ],
    "iPhone 17": [(256, 8, 12256000), (512, 8, 15899000)],
    "iPhone 16 Pro Max": [
        (256, 8, 16178000), (512, 8, 17978000), (1024, 8, 20178000),
    ],
    "iPhone 16 Pro": [
        (128, 8, 10662500), (256, 8, 11216000),
        (512, 8, 16272000), (1024, 8, 18899000),
    ],
    "iPhone 16": [
        (128, 8, 10469000), (256, 8, 11300000), (512, 8, 12500000),
    ],
    "iPhone 15": [
        (128, 6, 8619000), (256, 6, 9490000), (512, 6, 10390000),
    ],
}


def upgrade():
    conn = op.get_bind()
    products = sa.table(
        "products",
        sa.column("id", sa.Integer),
        sa.column("brand", sa.String(80)),
        sa.column("model", sa.String(120)),
    )
    variants = sa.table(
        "product_variants",
        sa.column("id", sa.Integer),
        sa.column("product_id", sa.Integer),
        sa.column("color", sa.String(50)),
        sa.column("storage_gb", sa.Integer),
        sa.column("ram_gb", sa.Integer),
        sa.column("price_uzs", sa.Numeric(14, 2)),
    )

    for model, tiers in TIERS.items():
        product_id = conn.execute(
            sa.select(products.c.id).where(
                products.c.brand == "Apple",
                products.c.model == model,
            )
        ).scalar_one_or_none()
        if product_id is None:
            continue

        colors = list(conn.execute(
            sa.select(variants.c.color)
            .where(variants.c.product_id == product_id)
            .distinct()
        ).scalars())
        if not colors:
            colors = ["Black"]

        existing = {
            (row.color.strip().lower(), row.storage_gb, row.ram_gb)
            for row in conn.execute(
                sa.select(
                    variants.c.color, variants.c.storage_gb, variants.c.ram_gb
                ).where(variants.c.product_id == product_id)
            ).all()
        }

        additions = []
        for color in colors:
            for storage, ram, price in tiers:
                key = (color.strip().lower(), storage, ram)
                if key not in existing:
                    additions.append({
                        "product_id": product_id,
                        "color": color,
                        "storage_gb": storage,
                        "ram_gb": ram,
                        "price_uzs": price,
                    })
                    existing.add(key)

        if additions:
            conn.execute(variants.insert(), additions)


def downgrade():
    # Keep catalog variants to avoid breaking customer orders or applications.
    pass
