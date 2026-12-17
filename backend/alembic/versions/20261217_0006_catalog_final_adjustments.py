"""Finalize phone catalog colors, galleries, specifications, prices and iPhone 17."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0006"
down_revision = "20261217_0005"
branch_labels = None
depends_on = None


def upgrade():
    conn = op.get_bind()
    products = sa.table(
        "products",
        sa.column("id", sa.Integer, primary_key=True),
        sa.column("brand", sa.String),
        sa.column("model", sa.String),
        sa.column("description", sa.Text),
        sa.column("condition", sa.String),
        sa.column("image_url", sa.String),
        sa.column("gallery_images", sa.JSON),
        sa.column("is_active", sa.Boolean),
    )
    variants = sa.table(
        "product_variants",
        sa.column("id", sa.Integer, primary_key=True),
        sa.column("product_id", sa.Integer),
        sa.column("color", sa.String),
        sa.column("storage_gb", sa.Integer),
        sa.column("ram_gb", sa.Integer),
        sa.column("price_uzs", sa.Numeric(14, 2)),
    )

    def product_id(brand, model):
        return conn.execute(
            sa.select(products.c.id).where(
                products.c.brand == brand, products.c.model == model
            )
        ).scalar_one()

    def gallery(brand, model, image, images, description=None):
        values = {"image_url": image, "gallery_images": images}
        if description is not None:
            values["description"] = description
        conn.execute(
            products.update()
            .where(products.c.brand == brand, products.c.model == model)
            .values(**values)
        )

    def rename_color(pid, old, new):
        conn.execute(
            variants.update()
            .where(variants.c.product_id == pid, variants.c.color == old)
            .values(color=new)
        )

    def add_variant_if_missing(pid, color, storage, ram, price):
        exists = conn.execute(
            sa.select(variants.c.id).where(
                variants.c.product_id == pid,
                variants.c.color == color,
                variants.c.storage_gb == storage,
                variants.c.ram_gb == ram,
            )
        ).first()
        if not exists:
            conn.execute(variants.insert().values(
                product_id=pid, color=color, storage_gb=storage,
                ram_gb=ram, price_uzs=price,
            ))

    # Redmi 17: correct physical RAM configurations and official color names.
    pid = product_id("Xiaomi", "Redmi 17")
    rename_color(pid, "Blue", "Deep Blue")
    rename_color(pid, "Silver", "Oak Green")
    conn.execute(
        variants.update()
        .where(variants.c.product_id == pid, variants.c.ram_gb == 8)
        .values(ram_gb=6)
    )
    for color in ("Black", "Deep Blue", "Oak Green"):
        add_variant_if_missing(pid, color, 256, 4, 2730000)
        add_variant_if_missing(pid, color, 128, 6, 2820000)
    conn.execute(variants.update().where(
        variants.c.product_id == pid,
        variants.c.storage_gb == 256, variants.c.ram_gb == 6
    ).values(price_uzs=3120000))
    gallery(
        "Xiaomi", "Redmi 17",
        "https://imagedelivery.net/JAV112JY973Crznn4xb8Sg/903a8a51-778d-41a1-4f44-a03542b0bf00/public",
        [
            "https://imagedelivery.net/JAV112JY973Crznn4xb8Sg/903a8a51-778d-41a1-4f44-a03542b0bf00/public",
            "https://media.bakuelectronics.az/media/inventImages/Smartfon_Xiaomi_Redmi_17_8GB256GB_Blue_4.webp",
            "https://xstore.md/images/product/2026/08/xiaomi-redmi-17-4g-6-xstore-md-49.jpg",
        ],
        "6.9″ IPS 120 Гц; MediaTek Helio G91-Ultra; основная камера 50 МП и вспомогательный сенсор; фронтальная 8 МП; аккумулятор 7500 мА·ч; зарядка 45 Вт; IP64; 4G; microSD до 2 ТБ. Глобальные варианты памяти: 4/128, 4/256, 6/128 и 6/256 ГБ."
    )

    # Redmi Note 17: official retail finish names and individual rear photos.
    pid = product_id("Xiaomi", "Redmi Note 17")
    rename_color(pid, "Mint Green", "Sky Teal")
    rename_color(pid, "Star Purple", "Celestial Purple")
    gallery(
        "Xiaomi", "Redmi Note 17",
        "https://xstore.md/images/product/2026/09/xiaomi-redmi-note-17-4g-6-xstore-md-34.jpg",
        [
            "https://xstore.md/images/product/2026/09/xiaomi-redmi-note-17-4g-6-xstore-md-34.jpg",
            "https://xstore.md/images/product/2026/09/xiaomi-redmi-note-17-4g-10-xstore-md-6.jpg",
            "https://www.mobiledokan.com/media/xiaomi-redmi-note-17-celestial-purple-back-side-image.webp",
        ],
        "6.99″ AMOLED 120 Гц; Snapdragon 6s 4G Gen 2; основная камера 50 МП; фронтальная 16 МП; аккумулятор 7700 мА·ч; зарядка 45 Вт; защита IP65; конфигурации 6/256 и 8/256 ГБ. Региональную версию уточнять при заказе."
    )

    # Samsung Galaxy A18: real color photos and full specifications.
    gallery(
        "Samsung", "Galaxy A18",
        "https://xstore.md/images/product/2026/10/samsung-galaxy-a18-4g-7-xstore-md-34.jpg",
        [
            "https://xstore.md/images/product/2026/10/samsung-galaxy-a18-4g-7-xstore-md-34.jpg",
            "https://xstore.md/images/product/2026/10/samsung-galaxy-a18-4g-5-xstore-md-32.jpg",
            "https://xstore.md/images/product/2026/10/samsung-galaxy-a18-4g-7-xstore-md-33.jpg",
        ],
        "6.7″ Super AMOLED FHD+ 90 Гц; Exynos 1610; камеры 50+5+2 МП; фронтальная 13 МП; аккумулятор 5000 мА·ч; зарядка 25 Вт; IP64; 4G; microSD. Конфигурации 4/128, 6/128 и 8/256 ГБ."
    )

    # HONOR X9d: all four official color finishes.
    gallery(
        "HONOR", "X9d",
        "https://radius.uz/_next/image?q=75&url=https%3A%2F%2Fnew.api.radius.uz%2Fmedia%2Fthumbnails%2Fproducts%2Fc0f10020-45bd-490c-a39b-1a16860b378f_6_31608809_thumbnail_2048.webp&w=1024",
        [
            "https://radius.uz/_next/image?q=75&url=https%3A%2F%2Fnew.api.radius.uz%2Fmedia%2Fthumbnails%2Fproducts%2Fc0f10020-45bd-490c-a39b-1a16860b378f_6_31608809_thumbnail_2048.webp&w=1024",
            "https://cdn.allmarket.ge/2511/01/10/78/33/e44abd23fc6d42a8a62a0faabab2abc6/mobiluri-teleponi-honor-x9d-8gb-256gb-5g-nfc-forest-green-4.png",
            "https://indexiq.ru/storage/photo/resized/xy_1200x1200/f/upz0vutzgti52ma_a1336c.jpg.webp",
            "https://syomastore.ru/wa-data/public/shop/products/21/65/6521/images/29565/29565.970.jpeg",
        ],
        "6.79″ AMOLED 120 Гц; Snapdragon 6 Gen 4; основная камера 108 МП с OIS; фронтальная 16 МП; аккумулятор 8300 мА·ч; зарядка 66 Вт; 5G; NFC; защита от воды и пыли. Варианты 8/256 и 12/256 ГБ."
    )

    gallery(
        "Samsung", "Galaxy A17",
        "https://i0.wp.com/doctormobile.lk/wp-content/uploads/Galaxy-A17-2.webp?fit=1000%2C1000&ssl=1",
        ["https://i0.wp.com/doctormobile.lk/wp-content/uploads/Galaxy-A17-2.webp?fit=1000%2C1000&ssl=1"],
        "6.7″ Super AMOLED FHD+ 90 Гц; 8-ядерный процессор (вариант зависит от 4G/5G региона); камеры 50 МП OIS + 5 МП ультраширокая + 2 МП макро; фронтальная 13 МП; аккумулятор 5000 мА·ч; зарядка 25 Вт; IP54; до 6 поколений обновлений ОС."
    )

    # Redmi Note 15 Pro official colors and details.
    pid = product_id("Xiaomi", "Redmi Note 15 Pro")
    rename_color(pid, "Light Blue", "Glacier Blue")
    rename_color(pid, "Gold", "Titanium Gray")
    gallery(
        "Xiaomi", "Redmi Note 15 Pro",
        "https://i02.appmifile.com/469_operator_sg/19/12/2025/c452c7aecfab624349d034d5ddd7573c.png",
        ["https://i02.appmifile.com/469_operator_sg/19/12/2025/c452c7aecfab624349d034d5ddd7573c.png"],
        "6.77″ AMOLED 120 Гц; MediaTek Helio G200-Ultra (4G); основная камера 200 МП с OIS и 8 МП ультраширокая; фронтальная 32 МП; аккумулятор 6500 мА·ч; зарядка 45 Вт; IP65; NFC зависит от региона."
    )

    # HONOR X8e: correct three colors, storage combinations and price.
    pid = product_id("HONOR", "X8e")
    rename_color(pid, "Black", "Velvet Black")
    rename_color(pid, "Silver", "Desert Gold")
    rename_color(pid, "Blue", "Sunrise Orange")
    conn.execute(variants.update().where(
        variants.c.product_id == pid, variants.c.storage_gb == 128
    ).values(price_uzs=3020000))
    conn.execute(variants.update().where(
        variants.c.product_id == pid, variants.c.storage_gb == 256
    ).values(price_uzs=3920000))
    gallery(
        "HONOR", "X8e",
        "https://www.honor.com/content/dam/honor/global/products/smartphone/honor-x8e/images/kv/honor-x8e-kv.png",
        ["https://www.honor.com/content/dam/honor/global/products/smartphone/honor-x8e/images/kv/honor-x8e-kv.png"],
        "6.87″ TFT LCD 120 Гц; Snapdragon 685; основная камера 108 МП; фронтальная 5 МП; аккумулятор 7700 мА·ч; зарядка 45 Вт; NFC; 4G; MagicOS 10. Цвета: Desert Gold, Sunrise Orange, Velvet Black. Память 6/128 и 6/256 ГБ."
    )

    # Apple iPhone 14, 15 and 16 galleries and competitive price positions.
    gallery(
        "Apple", "iPhone 14",
        "https://www.pbtech.co.nz/imgprod/M/P/MPHAPP514010__2.jpg?h=120056655",
        [
            "https://www.pbtech.co.nz/imgprod/M/P/MPHAPP514010__2.jpg?h=120056655",
            "https://api.icity-store.ru/images/icity-image-692fdd9cb7cd96.89506725.png",
            "https://img.pccomponentes.com/articles/1058/10581405/3813-apple-iphone-14-128gb-productred-libre-mejor-precio.jpg",
            "https://payalnya.com.ua/images/thumbnails/600/600/detailed/26/iphone-14-finish-select-202209-6-1inch-blue_av1_geo_us_w2m1-88.jpg",
            "https://shoptopnotch.ca/cdn/shop/files/apple_iphone_14_purple_mauve_2afa6a53-7708-4097-aac5-3c56376d1bf1_1800x1800.png?v=1775267872",
            "https://xstore.md/images/product/2023/11/Apple-iPhone-14---256GB%2C-Yellow-%285%29.jpg",
        ],
        "6.1″ Super Retina XDR OLED; A15 Bionic; камеры 12+12 МП; фронтальная TrueDepth 12 МП; Face ID; 5G; Lightning; MagSafe; IP68."
    )
    gallery(
        "Apple", "iPhone 15",
        "https://www.technodom.kz/_next/image?q=85&url=https%3A%2F%2Fapi.technodom.kz%2Ff3%2Fapi%2Fv1%2Fimages%2F800%2F800%2Fsmartfon_apple_iphone_15_128gb_black_mtp03_274372_3.jpg&w=3840",
        [
            "https://www.technodom.kz/_next/image?q=85&url=https%3A%2F%2Fapi.technodom.kz%2Ff3%2Fapi%2Fv1%2Fimages%2F800%2F800%2Fsmartfon_apple_iphone_15_128gb_black_mtp03_274372_3.jpg&w=3840",
            "https://www.technodom.kz/_next/image?q=85&url=https%3A%2F%2Fapi.technodom.kz%2Ff3%2Fapi%2Fv1%2Fimages%2F800%2F800%2Fsmartfon_apple_iphone_15_128gb_blue_mtp43_274375_3.jpg&w=3840",
            "https://www.cloud-storefiles.com/static/35313_1695803878599yo4c4zu.png",
            "https://cdn-shopkit.com/usercontent/icare-market/media/images/ccd3fbc-233042-iphone15_y1_2__2.jpg",
            "https://www.cloud-storefiles.com/static/35314_1695804190npebj0vkfk.png",
        ],
        "6.1″ Super Retina XDR OLED с Dynamic Island; A16 Bionic; камеры 48+12 МП; фронтальная 12 МП; USB-C; 5G; Face ID; IP68."
    )
    gallery(
        "Apple", "iPhone 16",
        "https://www.apple.com/v/iphone-16/c/images/overview/design/all_colors__flhn5cmb1t26_xlarge.jpg",
        ["https://www.apple.com/v/iphone-16/c/images/overview/design/all_colors__flhn5cmb1t26_xlarge.jpg"],
        "6.1″ Super Retina XDR OLED с Dynamic Island; A18; камеры 48 МП Fusion + 12 МП ультраширокая; Camera Control и Action Button; USB-C; 5G; Face ID; IP68."
    )
    iphone14_id = product_id("Apple", "iPhone 14")
    conn.execute(variants.update().where(
        variants.c.product_id == iphone14_id, variants.c.storage_gb == 128
    ).values(price_uzs=7850000))
    conn.execute(variants.update().where(
        variants.c.product_id == iphone14_id, variants.c.storage_gb == 256
    ).values(price_uzs=10050000))

    # Add iPhone 17 if the preceding catalogue seed did not already add it.
    iphone17_id = conn.execute(sa.select(products.c.id).where(
        products.c.brand == "Apple", products.c.model == "iPhone 17"
    )).scalar_one_or_none()
    if iphone17_id is None:
        iphone17_photo = "https://olcha.uz/image/700x700/products/cdn_1/supplier/stores/1/2025-09-10/KHGO5frM8mB3jSQt8JqpjTBlJVjMNvvJgXx15BmBhEBzXJxhhEX1aZsC9t7z.jpg"
        iphone17_id = conn.execute(products.insert().values(
            brand="Apple", model="iPhone 17",
            description="6.3″ Super Retina XDR OLED ProMotion 120 Гц; A19; двойная камера 48+48 МП; фронтальная 18 МП Center Stage; USB-C; 5G; Face ID; IP68. Память 256/512 ГБ. Цвета Black, White, Mist Blue, Sage, Lavender.",
            condition="new", image_url=iphone17_photo, gallery_images=[iphone17_photo], is_active=True,
        ).returning(products.c.id)).scalar_one()
        conn.execute(variants.insert(), [
            {"product_id": iphone17_id, "color": color, "storage_gb": storage,
             "ram_gb": 8, "price_uzs": price}
            for color in ("Black", "White", "Mist Blue", "Sage", "Lavender")
            for storage, price in ((256, 11700000), (512, 18350000))
        ])

    # Keep iPhone 15 and 16 below current local minimums by a small, controlled margin.
    iphone15_id = product_id("Apple", "iPhone 15")
    conn.execute(variants.update().where(
        variants.c.product_id == iphone15_id, variants.c.storage_gb == 128
    ).values(price_uzs=8450000))
    conn.execute(variants.update().where(
        variants.c.product_id == iphone15_id, variants.c.storage_gb == 256
    ).values(price_uzs=9450000))
    conn.execute(variants.update().where(
        variants.c.product_id == iphone15_id, variants.c.storage_gb == 512
    ).values(price_uzs=11250000))
    iphone16_id = product_id("Apple", "iPhone 16")
    conn.execute(variants.update().where(
        variants.c.product_id == iphone16_id, variants.c.storage_gb == 128
    ).values(price_uzs=10250000))
    conn.execute(variants.update().where(
        variants.c.product_id == iphone16_id, variants.c.storage_gb == 256
    ).values(price_uzs=11450000))

    # Keep the rest of the catalogue aligned with verified local prices.
    redmi17_id = product_id("Xiaomi", "Redmi 17")
    conn.execute(variants.update().where(
        variants.c.product_id == redmi17_id,
        variants.c.storage_gb == 256, variants.c.ram_gb == 4
    ).values(price_uzs=2730000))
    conn.execute(variants.update().where(
        variants.c.product_id == redmi17_id,
        variants.c.storage_gb == 128, variants.c.ram_gb == 6
    ).values(price_uzs=2820000))
    conn.execute(variants.update().where(
        variants.c.product_id == redmi17_id,
        variants.c.storage_gb == 256, variants.c.ram_gb == 6
    ).values(price_uzs=3120000))


def downgrade():
    pass
