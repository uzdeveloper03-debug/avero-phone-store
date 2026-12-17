"""Replace the temporary catalog with a researched Uzbekistan smartphone lineup.

Prices are indicative entry prices gathered from local comparison listings on 2026-12-14;
higher storage tiers use indicative increments and must be confirmed by the shop owner.
No product photos or stock quantities are created.
"""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0028"
down_revision = "20261217_0027"
branch_labels = None
depends_on = None

# (brand, model, description, [(storage_gb, ram_gb, indicative_price_uzs), ...])
CATALOG = [
    ("Apple", "iPhone 18 Pro Max", "Флагман Apple Pro Max. Доступны разные конфигурации встроенной памяти. Фото добавляется магазином.", [(256, 12, 21799000), (512, 12, 23599000), (1024, 12, 26499000), (2048, 12, 30499000)]),
    ("Apple", "iPhone 18 Pro", "Флагман Apple Pro с профессиональной камерой и несколькими вариантами памяти. Фото добавляется магазином.", [(256, 12, 18599000), (512, 12, 20999000), (1024, 12, 23999000), (2048, 12, 27999000)]),
    ("Apple", "iPhone 17 Pro Max", "Флагман Apple Pro Max. Доступны версии 256 ГБ, 512 ГБ и 1 ТБ. Фото добавляется магазином.", [(256, 12, 16456000), (512, 12, 19402000), (1024, 12, 22456000), (2048, 12, 25456000)]),
    ("Apple", "iPhone 17 Pro", "Флагман Apple Pro. Доступны версии 256 ГБ, 512 ГБ и 1 ТБ. Фото добавляется магазином.", [(256, 12, 16199000), (512, 12, 18492000), (1024, 12, 21199000)]),
    ("Apple", "iPhone 17", "Смартфон Apple iPhone 17. Доступны конфигурации 256 ГБ и 512 ГБ. Фото добавляется магазином.", [(256, 8, 12256000), (512, 8, 15899000)]),
    ("Apple", "iPhone 16 Pro Max", "Флагман Apple Pro Max предыдущего поколения. Доступны разные варианты памяти. Фото добавляется магазином.", [(256, 8, 16178000), (512, 8, 17978000), (1024, 8, 20178000)]),
    ("Apple", "iPhone 16", "Смартфон Apple iPhone 16. Доступны конфигурации 128 ГБ и 256 ГБ. Фото добавляется магазином.", [(128, 8, 10469000), (256, 8, 11300000)]),
    ("Apple", "iPhone 15", "Смартфон Apple iPhone 15. Доступны конфигурации 128 ГБ и 256 ГБ. Фото добавляется магазином.", [(128, 6, 8619000), (256, 6, 9490000)]),
    ("Samsung", "Galaxy S26 Ultra", "Флагман Samsung Galaxy Ultra. Доступны версии 256 ГБ, 512 ГБ и 1 ТБ. Фото добавляется магазином.", [(256, 12, 13909000), (512, 12, 15490000), (1024, 16, 17990000)]),
    ("Samsung", "Galaxy S26", "Флагманский смартфон Samsung Galaxy S. Доступны версии 256 ГБ и 512 ГБ. Фото добавляется магазином.", [(256, 12, 10919000), (512, 12, 12290000)]),
    ("Samsung", "Galaxy A57 5G", "Смартфон Samsung Galaxy A57 5G. Доступны версии 128 ГБ и 256 ГБ. Фото добавляется магазином.", [(128, 8, 5109000), (256, 8, 5690000)]),
    ("Samsung", "Galaxy A37 5G", "Смартфон Samsung Galaxy A37 5G. Доступны версии 128 ГБ и 256 ГБ. Фото добавляется магазином.", [(128, 8, 4479000), (256, 8, 5149000)]),
    ("Samsung", "Galaxy A27 5G", "Смартфон Samsung Galaxy A27 5G. Доступны версии 128 ГБ и 256 ГБ. Фото добавляется магазином.", [(128, 6, 3523000), (256, 8, 4200000)]),
    ("Samsung", "Galaxy A18", "Популярная линейка Samsung Galaxy A. Доступны версии 128 ГБ и 256 ГБ. Фото добавляется магазином.", [(128, 4, 2515000), (128, 6, 2690000), (256, 8, 3000000)]),
    ("Samsung", "Galaxy A17", "Популярная линейка Samsung Galaxy A. Доступны версии 128 ГБ и 256 ГБ. Фото добавляется магазином.", [(128, 6, 2349000), (256, 8, 2690000)]),
    ("Samsung", "Galaxy A08", "Доступный смартфон Samsung Galaxy A. Доступны версии 128 ГБ и 256 ГБ. Фото добавляется магазином.", [(128, 4, 2193517), (128, 6, 2390000), (256, 6, 2600000)]),
    ("Xiaomi", "Redmi Note 17 Pro Max 5G", "Смартфон Xiaomi Redmi Note Pro Max 5G. Доступны версии 128 ГБ, 256 ГБ и 512 ГБ. Фото добавляется магазином.", [(128, 8, 5499000), (256, 8, 5590000), (512, 8, 5949000)]),
    ("Xiaomi", "Redmi Note 17 Pro 5G", "Смартфон Xiaomi Redmi Note Pro 5G. Доступны версии 128 ГБ, 256 ГБ и 512 ГБ. Фото добавляется магазином.", [(128, 6, 3599000), (256, 8, 4099000), (512, 8, 4599000)]),
    ("Xiaomi", "Redmi Note 17", "Популярная серия Xiaomi Redmi Note. Доступны версии 128 ГБ и 256 ГБ. Фото добавляется магазином.", [(128, 4, 2660000), (256, 6, 3090000)]),
    ("Xiaomi", "Redmi 17", "Популярный смартфон Xiaomi Redmi. Доступны версии 128 ГБ и 256 ГБ. Фото добавляется магазином.", [(128, 4, 2280000), (256, 8, 2790000)]),
    ("Xiaomi", "Xiaomi 17T Pro", "Смартфон Xiaomi серии T Pro. Доступны версии 256 ГБ и 512 ГБ. Фото добавляется магазином.", [(256, 12, 9799000), (512, 12, 11290000), (1024, 12, 12990000)]),
    ("Xiaomi", "Xiaomi 17T", "Смартфон Xiaomi серии T. Доступны версии 256 ГБ и 512 ГБ. Фото добавляется магазином.", [(256, 12, 7369000), (512, 12, 8990000)]),
    ("HONOR", "X9d", "Смартфон HONOR X9d. Доступны конфигурации памяти для разных потребностей. Фото добавляется магазином.", [(256, 8, 4999000), (256, 12, 5590000)]),
    ("HONOR", "X9e Pro", "Смартфон HONOR X9e Pro. Доступны конфигурации 256 ГБ с разным объёмом RAM. Фото добавляется магазином.", [(256, 6, 5399000), (256, 8, 6090000)]),
    ("HONOR", "X8d", "Смартфон HONOR X8d. Доступны версии 128 ГБ и 256 ГБ. Фото добавляется магазином.", [(128, 8, 3399000), (256, 8, 3990000)]),
    ("HONOR", "X8e", "Смартфон HONOR X8e. Доступны версии 128 ГБ и 256 ГБ. Фото добавляется магазином.", [(128, 6, 3079000), (256, 6, 3599000)]),
    ("HONOR", "600 Pro", "Смартфон HONOR 600 Pro. Доступна конфигурация 512 ГБ. Фото добавляется магазином.", [(512, 12, 10088000)]),
    ("HONOR", "600", "Смартфон HONOR 600. Доступны версии 256 ГБ и 512 ГБ. Фото добавляется магазином.", [(256, 8, 6228043), (512, 8, 7290000)]),
]

def upgrade():
    bind = op.get_bind()
    # Remove the current temporary catalog item when it has no purchase/application
    # history. If history exists, preserve its foreign-key targets but hide it.
    product_ids = [row[0] for row in bind.execute(sa.text("SELECT id FROM products")).all()]
    for product_id in product_ids:
        linked = bind.execute(sa.text("""
            SELECT
              EXISTS (
                SELECT 1 FROM orders o
                JOIN product_variants v ON v.id = o.variant_id
                WHERE v.product_id = :pid
              )
              OR EXISTS (
                SELECT 1 FROM installment_applications a
                JOIN product_variants v ON v.id = a.variant_id
                WHERE v.product_id = :pid
              )
        """), {"pid": product_id}).scalar_one()
        bind.execute(sa.text("DELETE FROM product_photos WHERE product_id = :pid"), {"pid": product_id})
        if linked:
            bind.execute(sa.text("UPDATE products SET is_active = false, image_url = NULL, gallery_images = '[]' WHERE id = :pid"), {"pid": product_id})
        else:
            bind.execute(sa.text("DELETE FROM products WHERE id = :pid"), {"pid": product_id})

    product_table = sa.table(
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
    variant_table = sa.table(
        "product_variants",
        sa.column("product_id", sa.Integer),
        sa.column("color", sa.String(50)),
        sa.column("storage_gb", sa.Integer),
        sa.column("ram_gb", sa.Integer),
        sa.column("price_uzs", sa.Numeric(14, 2)),
    )

    for brand, model, description, configs in CATALOG:
        result = bind.execute(product_table.insert().values(
            brand=brand,
            model=model,
            description=description,
            condition="new",
            image_url=None,
            gallery_images=[],
            is_active=True,
        ).returning(product_table.c.id))
        product_id = result.scalar_one()
        bind.execute(variant_table.insert(), [
            {
                "product_id": product_id,
                "color": "Black",
                "storage_gb": storage,
                "ram_gb": ram,
                "price_uzs": price,
            }
            for storage, ram, price in configs
        ])

def downgrade():
    # Product catalog content is intentionally retained on downgrade.
    pass
