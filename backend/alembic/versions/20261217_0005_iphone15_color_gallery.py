"""Refresh catalog galleries with individual iPhone 15 color photographs."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0005"
down_revision = "20261217_0004"
branch_labels = None
depends_on = None


def upgrade():
    products = sa.table(
        "products",
        sa.column("id", sa.Integer, primary_key=True),
        sa.column("brand", sa.String),
        sa.column("model", sa.String),
        sa.column("image_url", sa.String),
        sa.column("gallery_images", sa.JSON),
        sa.column("description", sa.Text),
        sa.column("condition", sa.String),
        sa.column("is_active", sa.Boolean),
    )
    op.get_bind().execute(
        products.update()
        .where(products.c.brand == "Apple", products.c.model == "iPhone 15")
        .values(
            image_url="https://www.technodom.kz/_next/image?q=85&url=https%3A%2F%2Fapi.technodom.kz%2Ff3%2Fapi%2Fv1%2Fimages%2F800%2F800%2Fsmartfon_apple_iphone_15_128gb_black_mtp03_274372_3.jpg&w=3840",
            gallery_images=[
                "https://www.technodom.kz/_next/image?q=85&url=https%3A%2F%2Fapi.technodom.kz%2Ff3%2Fapi%2Fv1%2Fimages%2F800%2F800%2Fsmartfon_apple_iphone_15_128gb_black_mtp03_274372_3.jpg&w=3840",
                "https://www.technodom.kz/_next/image?q=85&url=https%3A%2F%2Fapi.technodom.kz%2Ff3%2Fapi%2Fv1%2Fimages%2F800%2F800%2Fsmartfon_apple_iphone_15_128gb_blue_mtp43_274375_3.jpg&w=3840",
                "https://www.cloud-storefiles.com/static/35313_1695803878599yo4c4zu.png",
                "https://cdn-shopkit.com/usercontent/icare-market/media/images/ccd3fbc-233042-iphone15_y1_2__2.jpg",
                "https://www.cloud-storefiles.com/static/35314_1695804190npebj0vkfk.png",
            ],
        )
    )

    op.get_bind().execute(
        products.update()
        .where(products.c.brand == "Apple", products.c.model == "iPhone 14")
        .values(
            image_url="https://www.pbtech.co.nz/imgprod/M/P/MPHAPP514010__2.jpg?h=120056655",
            gallery_images=[
                "https://www.pbtech.co.nz/imgprod/M/P/MPHAPP514010__2.jpg?h=120056655",
                "https://api.icity-store.ru/images/icity-image-692fdd9cb7cd96.89506725.png",
                "https://img.pccomponentes.com/articles/1058/10581405/3813-apple-iphone-14-128gb-productred-libre-mejor-precio.jpg",
                "https://payalnya.com.ua/images/thumbnails/600/600/detailed/26/iphone-14-finish-select-202209-6-1inch-blue_av1_geo_us_w2m1-88.jpg",
                "https://shoptopnotch.ca/cdn/shop/files/apple_iphone_14_purple_mauve_2afa6a53-7708-4097-aac5-3c56376d1bf1_1800x1800.png?v=1775267872",
                "https://xstore.md/images/product/2023/11/Apple-iPhone-14---256GB%2C-Yellow-%285%29.jpg",
            ],
        )
    )


    conn = op.get_bind()
    product_ids = sa.table(
        "products", sa.column("id", sa.Integer, primary_key=True),
        sa.column("brand", sa.String), sa.column("model", sa.String),
    )
    variants = sa.table(
        "product_variants", sa.column("product_id", sa.Integer),
        sa.column("color", sa.String), sa.column("storage_gb", sa.Integer),
        sa.column("ram_gb", sa.Integer), sa.column("price_uzs", sa.Numeric(14, 2)),
    )
    # REDMI 17 global 4G retail configurations: 4/128, 4/256, 6/128 and 6/256.
    redmi17_id = conn.execute(sa.select(product_ids.c.id).where(
        product_ids.c.brand == "Xiaomi", product_ids.c.model == "Redmi 17"
    )).scalar_one()
    conn.execute(variants.update().where(
        variants.c.product_id == redmi17_id, variants.c.color == "Blue"
    ).values(color="Deep Blue"))
    conn.execute(variants.update().where(
        variants.c.product_id == redmi17_id, variants.c.color == "Silver"
    ).values(color="Oak Green"))
    conn.execute(variants.update().where(
        variants.c.product_id == redmi17_id, variants.c.ram_gb == 8
    ).values(ram_gb=6))
    conn.execute(variants.insert(), [
        {"product_id": redmi17_id, "color": color, "storage_gb": storage,
         "ram_gb": ram, "price_uzs": price}
        for color in ("Black", "Deep Blue", "Oak Green")
        for storage, ram, price in ((256, 4, 2350000), (128, 6, 2420000))
    ])
    conn.execute(
        products.update()
        .where(products.c.brand == "Xiaomi", products.c.model == "Redmi 17")
        .values(
            image_url="https://imagedelivery.net/JAV112JY973Crznn4xb8Sg/903a8a51-778d-41a1-4f44-a03542b0bf00/public",
            gallery_images=[
                "https://imagedelivery.net/JAV112JY973Crznn4xb8Sg/903a8a51-778d-41a1-4f44-a03542b0bf00/public",
                "https://media.bakuelectronics.az/media/inventImages/Smartfon_Xiaomi_Redmi_17_8GB256GB_Blue_4.webp",
                "https://xstore.md/images/product/2026/08/xiaomi-redmi-17-4g-6-xstore-md-49.jpg",
            ],
            description="6.9″ IPS 120 Гц; MediaTek Helio G91-Ultra; основная камера 50 МП и вспомогательный сенсор; фронтальная 8 МП; аккумулятор 7500 мА·ч; зарядка 45 Вт; IP64; 4G; microSD до 2 ТБ. Глобальные варианты памяти: 4/128, 4/256, 6/128 и 6/256 ГБ."
        )
    )

    # Correct Redmi Note 17 finishes and use separate color-specific product photos.
    conn.execute(
        variants.update()
        .where(variants.c.product_id.in_(
            sa.select(product_ids.c.id).where(
                product_ids.c.brand == "Xiaomi", product_ids.c.model == "Redmi Note 17"
            )
        ), variants.c.color == "Mint Green")
        .values(color="Sky Teal")
    )
    conn.execute(
        variants.update()
        .where(variants.c.product_id.in_(
            sa.select(product_ids.c.id).where(
                product_ids.c.brand == "Xiaomi", product_ids.c.model == "Redmi Note 17"
            )
        ), variants.c.color == "Star Purple")
        .values(color="Celestial Purple")
    )
    conn.execute(
        products.update()
        .where(products.c.brand == "Xiaomi", products.c.model == "Redmi Note 17")
        .values(
            image_url="https://xstore.md/images/product/2026/09/xiaomi-redmi-note-17-4g-6-xstore-md-34.jpg",
            gallery_images=[
                "https://xstore.md/images/product/2026/09/xiaomi-redmi-note-17-4g-6-xstore-md-34.jpg",
                "https://xstore.md/images/product/2026/09/xiaomi-redmi-note-17-4g-10-xstore-md-6.jpg",
                "https://www.mobiledokan.com/media/xiaomi-redmi-note-17-celestial-purple-back-side-image.webp",
            ],
            description="6.99″ AMOLED 120 Гц; Snapdragon 6s 4G Gen 2; основная камера 50 МП; фронтальная 16 МП; аккумулятор 7700 мА·ч; зарядка 45 Вт; защита IP65; варианты памяти 6/128, 6/256 и 8/256 ГБ. Глобальную региональную версию уточнять при заказе."
        )
    )


    # Use manufacturer color names and only list memory options that are seeded.
    note15_ids = sa.select(product_ids.c.id).where(
        product_ids.c.brand == "Xiaomi", product_ids.c.model == "Redmi Note 15 Pro"
    )
    conn.execute(variants.update().where(
        variants.c.product_id.in_(note15_ids), variants.c.color == "Light Blue"
    ).values(color="Glacier Blue"))
    conn.execute(variants.update().where(
        variants.c.product_id.in_(note15_ids), variants.c.color == "Gold"
    ).values(color="Titanium Gray"))
    conn.execute(
        products.update()
        .where(products.c.brand == "Xiaomi", products.c.model == "Redmi Note 17")
        .values(description="6.99-inch AMOLED 120 Hz; Snapdragon 6s 4G Gen 2; main camera 50 MP; front camera 16 MP; 7700 mAh battery; 45 W charging; IP65; seeded configurations 6/256 and 8/256 GB.")
    )
    # Add the current-generation iPhone 17 with verified storage and color options.
    iphone17_exists = conn.execute(sa.select(product_ids.c.id).where(
        product_ids.c.brand == "Apple", product_ids.c.model == "iPhone 17"
    )).scalar_one_or_none()
    if iphone17_exists is None:
        iphone17_photo = "https://olcha.uz/image/700x700/products/cdn_1/supplier/stores/1/2025-09-10/KHGO5frM8mB3jSQt8JqpjTBlJVjMNvvJgXx15BmBhEBzXJxhhEX1aZsC9t7z.jpg"
        iphone17_id = conn.execute(products.insert().values(
            brand="Apple", model="iPhone 17",
            description="6.3-inch Super Retina XDR OLED ProMotion 120 Hz; Apple A19; dual rear cameras 48 MP + 48 MP; 18 MP Center Stage front camera; USB-C; 5G; Face ID; IP68. Storage 256/512 GB. Colors: Black, White, Mist Blue, Sage, Lavender.",
            condition="new", image_url=iphone17_photo, gallery_images=[iphone17_photo], is_active=True,
        ).returning(products.c.id)).scalar_one()
        conn.execute(variants.insert(), [
            {"product_id": iphone17_id, "color": color, "storage_gb": storage, "ram_gb": 8, "price_uzs": price}
            for color in ("Black", "White", "Mist Blue", "Sage", "Lavender")
            for storage, price in ((256, 11700000), (512, 18350000))
        ])
    # Set launch prices just below the verified lowest local offers, not far below the market.
    iphone14_ids = sa.select(product_ids.c.id).where(product_ids.c.brand == "Apple", product_ids.c.model == "iPhone 14")
    conn.execute(variants.update().where(variants.c.product_id.in_(iphone14_ids), variants.c.storage_gb == 128).values(price_uzs=7850000))
    conn.execute(variants.update().where(variants.c.product_id.in_(iphone14_ids), variants.c.storage_gb == 256).values(price_uzs=10050000))
    redmi17_ids = sa.select(product_ids.c.id).where(product_ids.c.brand == "Xiaomi", product_ids.c.model == "Redmi 17")
    conn.execute(variants.update().where(variants.c.product_id.in_(redmi17_ids), variants.c.storage_gb == 256, variants.c.ram_gb == 4).values(price_uzs=2730000))
    conn.execute(variants.update().where(variants.c.product_id.in_(redmi17_ids), variants.c.storage_gb == 128, variants.c.ram_gb == 6).values(price_uzs=2820000))
    conn.execute(variants.update().where(variants.c.product_id.in_(redmi17_ids), variants.c.storage_gb == 256, variants.c.ram_gb == 6).values(price_uzs=3120000))
    x8e_price_ids = sa.select(product_ids.c.id).where(product_ids.c.brand == "HONOR", product_ids.c.model == "X8e")
    conn.execute(variants.update().where(variants.c.product_id.in_(x8e_price_ids), variants.c.storage_gb == 256).values(price_uzs=3920000))
    # Samsung and HONOR color-specific photo galleries.
    conn.execute(
        products.update()
        .where(products.c.brand == "Samsung", products.c.model == "Galaxy A18")
        .values(
            image_url="https://xstore.md/images/product/2026/10/samsung-galaxy-a18-4g-7-xstore-md-34.jpg",
            gallery_images=[
                "https://xstore.md/images/product/2026/10/samsung-galaxy-a18-4g-7-xstore-md-34.jpg",
                "https://xstore.md/images/product/2026/10/samsung-galaxy-a18-4g-5-xstore-md-32.jpg",
                "https://xstore.md/images/product/2026/10/samsung-galaxy-a18-4g-7-xstore-md-33.jpg",
            ],
            description="6.7″ Super AMOLED FHD+ 90 Гц; Exynos 1610; камеры 50+5+2 МП; фронтальная 13 МП; аккумулятор 5000 мА·ч; зарядка 25 Вт; IP64; 4G; microSD. Конфигурации 4/128, 6/128 и 8/256 ГБ."
        )
    )
    conn.execute(
        products.update()
        .where(products.c.brand == "HONOR", products.c.model == "X9d")
        .values(
            image_url="https://radius.uz/_next/image?q=75&url=https%3A%2F%2Fnew.api.radius.uz%2Fmedia%2Fthumbnails%2Fproducts%2Fc0f10020-45bd-490c-a39b-1a16860b378f_6_31608809_thumbnail_2048.webp&w=1024",
            gallery_images=[
                "https://radius.uz/_next/image?q=75&url=https%3A%2F%2Fnew.api.radius.uz%2Fmedia%2Fthumbnails%2Fproducts%2Fc0f10020-45bd-490c-a39b-1a16860b378f_6_31608809_thumbnail_2048.webp&w=1024",
                "https://cdn.allmarket.ge/2511/01/10/78/33/e44abd23fc6d42a8a62a0faabab2abc6/mobiluri-teleponi-honor-x9d-8gb-256gb-5g-nfc-forest-green-4.png",
                "https://indexiq.ru/storage/photo/resized/xy_1200x1200/f/upz0vutzgti52ma_a1336c.jpg.webp",
                "https://syomastore.ru/wa-data/public/shop/products/21/65/6521/images/29565/29565.970.jpeg",
            ],
            description="6.79″ AMOLED 120 Гц; Snapdragon 6 Gen 4; основная камера 108 МП с OIS; фронтальная 16 МП; аккумулятор 8300 мА·ч; зарядка 66 Вт; 5G; NFC; защита корпуса от воды и пыли. Варианты 8/256 и 12/256 ГБ."
        )
    )
    conn.execute(
        products.update()
        .where(products.c.brand == "Samsung", products.c.model == "Galaxy A17")
        .values(
            image_url="https://i0.wp.com/doctormobile.lk/wp-content/uploads/Galaxy-A17-2.webp?fit=1000%2C1000&ssl=1",
            gallery_images=["https://i0.wp.com/doctormobile.lk/wp-content/uploads/Galaxy-A17-2.webp?fit=1000%2C1000&ssl=1"],
            description="6.7″ Super AMOLED FHD+ 90 Гц; Exynos 1330 (5G) или Helio G99 (4G) в зависимости от версии; камеры 50 МП OIS + 5 МП ультраширокая + 2 МП макро; фронтальная 13 МП; аккумулятор 5000 мА·ч; зарядка 25 Вт. Региональную версию уточнять."
        )
    )
    conn.execute(
        products.update()
        .where(products.c.brand == "Xiaomi", products.c.model == "Redmi Note 15 Pro")
        .values(
            image_url="https://i02.appmifile.com/469_operator_sg/19/12/2025/c452c7aecfab624349d034d5ddd7573c.png",
            gallery_images=["https://i02.appmifile.com/469_operator_sg/19/12/2025/c452c7aecfab624349d034d5ddd7573c.png"],
            description="6.77″ AMOLED 120 Гц; MediaTek Helio G200-Ultra (4G); основная камера 200 МП с OIS и 8 МП ультраширокая; фронтальная 32 МП; аккумулятор 6500 мА·ч; зарядка 45 Вт; IP65; NFC зависит от региона."
        )
    )
    conn.execute(
        products.update()
        .where(products.c.brand == "Apple", products.c.model == "iPhone 16")
        .values(
            image_url="https://www.apple.com/v/iphone-16/c/images/overview/design/all_colors__flhn5cmb1t26_xlarge.jpg",
            gallery_images=["https://www.apple.com/v/iphone-16/c/images/overview/design/all_colors__flhn5cmb1t26_xlarge.jpg"],
        )
    )
    # Correct HONOR X8e official finishes and keep the six retail memory/color combinations.
    x8e_ids = sa.select(product_ids.c.id).where(
        product_ids.c.brand == "HONOR", product_ids.c.model == "X8e"
    )
    conn.execute(variants.update().where(
        variants.c.product_id.in_(x8e_ids), variants.c.color == "Black"
    ).values(color="Velvet Black"))
    conn.execute(variants.update().where(
        variants.c.product_id.in_(x8e_ids), variants.c.color == "Silver"
    ).values(color="Desert Gold"))
    conn.execute(variants.update().where(
        variants.c.product_id.in_(x8e_ids), variants.c.color == "Blue"
    ).values(color="Sunrise Orange"))
    conn.execute(
        products.update()
        .where(products.c.brand == "HONOR", products.c.model == "X8e")
        .values(
            image_url="https://www.honor.com/content/dam/honor/global/products/smartphone/honor-x8e/images/kv/honor-x8e-kv.png",
            gallery_images=["https://www.honor.com/content/dam/honor/global/products/smartphone/honor-x8e/images/kv/honor-x8e-kv.png"],
            description="6.87″ TFT LCD 120 Гц; Snapdragon 685; основная камера 108 МП; фронтальная 5 МП; аккумулятор 7700 мА·ч; зарядка 45 Вт; NFC; 4G; MagicOS 10. Цвета: Desert Gold, Sunrise Orange, Velvet Black. Память 6/128 и 6/256 ГБ."
        )
    )
    conn.execute(
        variants.update()
        .where(variants.c.product_id.in_(x8e_ids), variants.c.color == "Desert Gold")
        .values(price_uzs=3020000)
    )
    conn.execute(
        variants.update()
        .where(variants.c.product_id.in_(x8e_ids), variants.c.color == "Sunrise Orange")
        .values(price_uzs=3020000)
    )
    conn.execute(
        variants.update()
        .where(variants.c.product_id.in_(x8e_ids), variants.c.color == "Velvet Black")
        .values(price_uzs=3020000)
    )

    details = [
        
        
        ("Samsung", "Galaxy A18", "6.7″ Super AMOLED FHD+ 90 Гц; Exynos, 8-ядерный; камеры 50+5+2 МП; фронтальная 13 МП; аккумулятор 5000 мА·ч; IP64; поддержка NFC зависит от региона."),
        ("Samsung", "Galaxy A17", "6.7″ Super AMOLED FHD+ 90 Гц; основная камера 50 МП с оптической стабилизацией, 5 МП ультраширокая и 2 МП макро; фронтальная 13 МП; аккумулятор 5000 мА·ч; зарядка 25 Вт."),
        ("HONOR", "X9d", "6.79″ AMOLED 120 Гц; Snapdragon 6 Gen 4; основная камера 108 МП; фронтальная 16 МП; аккумулятор 8300 мА·ч; зарядка 66 Вт; усиленная защита корпуса и влаги."),
        
        ("Xiaomi", "Redmi Note 15 Pro", "6.77″ AMOLED 120 Гц; MediaTek Helio G200-Ultra (версия 4G); основная камера 200 МП с OIS; аккумулятор 6500 мА·ч; зарядка 45 Вт; NFC зависит от региона."),
        ("Apple", "iPhone 14", "6.1″ Super Retina XDR OLED; чип A15 Bionic; основная система камер 12+12 МП; фронтальная TrueDepth 12 МП; Face ID; 5G; Lightning; MagSafe; защита IP68."),
        ("Apple", "iPhone 15", "6.1″ Super Retina XDR OLED с Dynamic Island; чип A16 Bionic; основная камера 48 МП и ультраширокая 12 МП; фронтальная 12 МП; USB-C; 5G; Face ID; защита IP68."),
        ("Apple", "iPhone 16", "6.1″ Super Retina XDR OLED с Dynamic Island; чип A18; камеры 48 МП Fusion и 12 МП ультраширокая; Camera Control и Action Button; USB-C; 5G; Face ID; защита IP68."),
    ]
    product_details = sa.table(
        "products", sa.column("brand", sa.String), sa.column("model", sa.String),
        sa.column("description", sa.Text),
    )
    for brand, model, description in details:
        op.get_bind().execute(
            product_details.update()
            .where(product_details.c.brand == brand, product_details.c.model == model)
            .values(description=description)
        )


def downgrade():
    pass
