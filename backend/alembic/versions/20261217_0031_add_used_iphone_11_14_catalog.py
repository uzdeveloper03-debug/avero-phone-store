"""Add good-condition used iPhone 11–14 families with local market pricing.

Prices are suggested retail prices in UZS based on Tashkent used listings checked
2026-12-17. Only the 'used' catalog condition is set; each physical handset must
still be inspected for an intact display, Face ID, cameras, battery and repairs.
"""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0031"
down_revision = "20261217_0030"
branch_labels = None
depends_on = None

# brand, model, manufacturer colors, (storage_gb, ram_gb, price_uzs)
USED_IPHONES = [
    ("iPhone 11", ["Black", "White", "Green", "Yellow", "Purple", "Product Red"],
     [(64, 4, 1550000), (128, 4, 1750000), (256, 4, 2000000)]),
    ("iPhone 11 Pro", ["Silver", "Space Gray", "Gold", "Midnight Green"],
     [(64, 4, 2700000), (256, 4, 3000000), (512, 4, 3800000)]),
    ("iPhone 11 Pro Max", ["Silver", "Space Gray", "Gold", "Midnight Green"],
     [(64, 4, 2900000), (256, 4, 3700000), (512, 4, 4300000)]),

    ("iPhone 12", ["Black", "White", "Product Red", "Green", "Blue", "Purple"],
     [(64, 4, 2100000), (128, 4, 2400000), (256, 4, 2700000)]),
    ("iPhone 12 Pro", ["Silver", "Graphite", "Gold", "Pacific Blue"],
     [(128, 6, 3000000), (256, 6, 3300000), (512, 6, 3700000)]),
    ("iPhone 12 Pro Max", ["Silver", "Graphite", "Gold", "Pacific Blue"],
     [(128, 6, 4900000), (256, 6, 5100000), (512, 6, 5500000)]),

    ("iPhone 13", ["Product Red", "Starlight", "Midnight", "Blue", "Pink", "Green"],
     [(128, 4, 4100000), (256, 4, 4300000), (512, 4, 4800000)]),
    ("iPhone 13 Pro", ["Graphite", "Gold", "Silver", "Sierra Blue", "Alpine Green"],
     [(128, 6, 4700000), (256, 6, 5100000), (512, 6, 5600000), (1024, 6, 6200000)]),
    ("iPhone 13 Pro Max", ["Graphite", "Gold", "Silver", "Sierra Blue", "Alpine Green"],
     [(128, 6, 6300000), (256, 6, 6500000), (512, 6, 7000000), (1024, 6, 7500000)]),

    ("iPhone 14", ["Midnight", "Starlight", "Product Red", "Blue", "Purple", "Yellow"],
     [(128, 6, 4800000), (256, 6, 5100000), (512, 6, 5700000)]),
    ("iPhone 14 Pro", ["Space Black", "Silver", "Gold", "Deep Purple"],
     [(128, 6, 6100000), (256, 6, 6200000), (512, 6, 6800000), (1024, 6, 7500000)]),
    ("iPhone 14 Pro Max", ["Space Black", "Silver", "Gold", "Deep Purple"],
     [(128, 6, 7600000), (256, 6, 7300000), (512, 6, 7900000), (1024, 6, 9100000)]),
]


def upgrade():
    conn = op.get_bind()
    products = sa.table(
        "products",
        sa.column("id", sa.Integer),
        sa.column("brand", sa.String(80)),
        sa.column("model", sa.String(120)),
        sa.column("description", sa.Text),
        sa.column("condition", sa.String(16)),
        sa.column("image_url", sa.String(500)),
        sa.column("gallery_images", sa.JSON),
        sa.column("is_active", sa.Boolean),
    )
    variants = sa.table(
        "product_variants",
        sa.column("product_id", sa.Integer),
        sa.column("color", sa.String(50)),
        sa.column("storage_gb", sa.Integer),
        sa.column("ram_gb", sa.Integer),
        sa.column("price_uzs", sa.Numeric(14, 2)),
    )

    for model, colors, configs in USED_IPHONES:
        product_id = conn.execute(
            sa.select(products.c.id).where(
                products.c.brand == "Apple",
                products.c.model == model,
            )
        ).scalar_one_or_none()

        if product_id is None:
            result = conn.execute(products.insert().values(
                brand="Apple",
                model=model,
                description=(
                    "Б/у смартфон в хорошем рабочем состоянии. "
                    "Для размещения в магазине допускается только экземпляр "
                    "с целым экраном без трещин, исправными Face ID, камерами, "
                    "динамиками и кнопками. Состояние аккумулятора и история "
                    "ремонта проверяются отдельно перед продажей. "
                    "Фото конкретного устройства добавляет магазин."
                ),
                condition="used",
                image_url=None,
                gallery_images=[],
                is_active=True,
            ).returning(products.c.id))
            product_id = result.scalar_one()
        else:
            conn.execute(products.update().where(
                products.c.id == product_id
            ).values(
                condition="used",
                description=(
                    "Б/у смартфон в хорошем рабочем состоянии. "
                    "Только экземпляр с целым экраном без трещин; "
                    "Face ID, камеры, динамики и кнопки должны быть исправны. "
                    "Состояние аккумулятора и история ремонта проверяются "
                    "отдельно перед продажей. Фото добавляет магазин."
                ),
                is_active=True,
            ))

        existing = {
            (row.color, row.storage_gb, row.ram_gb)
            for row in conn.execute(
                sa.select(
                    variants.c.color,
                    variants.c.storage_gb,
                    variants.c.ram_gb,
                ).where(variants.c.product_id == product_id)
            ).all()
        }
        rows = []
        for storage, ram, price in configs:
            for color in colors:
                if (color, storage, ram) not in existing:
                    rows.append({
                        "product_id": product_id,
                        "color": color,
                        "storage_gb": storage,
                        "ram_gb": ram,
                        "price_uzs": price,
                    })
        if rows:
            conn.execute(variants.insert(), rows)


def downgrade():
    # Retain used catalog entries to protect any customer/order references.
    pass
