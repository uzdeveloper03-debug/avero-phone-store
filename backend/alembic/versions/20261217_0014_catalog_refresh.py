"""Refresh phone descriptions and add current flagship models with local market pricing."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0014"
down_revision = "20261217_0013"
branch_labels = None
depends_on = None

# Price references: lowest comparable new-device listings found in Uzbekistan,
# checked 17 Dec 2026. Each listed launch configuration is set exactly 100,000 UZS below.
# Other storage tiers retain their relative premium where a same-tier live quote was unavailable.
DESCRIPTIONS = {
    ("Xiaomi", "Redmi 17"): (
        "ЭКРАН: 6,9″ IPS, до 120 Гц.\n"
        "ПРОЦЕССОР: MediaTek Helio G91-Ultra.\n"
        "КАМЕРЫ: основная 50 МП; фронтальная 8 МП.\n"
        "АККУМУЛЯТОР: 7 500 мА·ч, зарядка 45 Вт.\n"
        "ПАМЯТЬ: варианты 4/128, 4/256, 6/128 и 6/256 ГБ.\n"
        "ОСОБЕННОСТИ: защита IP64, 4G, поддержка microSD.\n"
        "Практичный смартфон с большим экраном и увеличенным временем автономной работы."
    ),
    ("Xiaomi", "Redmi Note 17"): (
        "ЭКРАН: 6,99″ AMOLED, 120 Гц.\n"
        "ПРОЦЕССОР: Snapdragon 6s 4G Gen 2.\n"
        "КАМЕРЫ: основная 50 МП; фронтальная 16 МП.\n"
        "АККУМУЛЯТОР: 7 700 мА·ч, зарядка 45 Вт.\n"
        "ПАМЯТЬ: 6/256 и 8/256 ГБ.\n"
        "ОСОБЕННОСТИ: защита IP65, стереозвук, версия 4G.\n"
        "Большой AMOLED-экран и ёмкая батарея для повседневных задач и развлечений."
    ),
    ("Samsung", "Galaxy A18"): (
        "ЭКРАН: 6,7″ Super AMOLED, FHD+, 90 Гц.\n"
        "ПРОЦЕССОР: Exynos 1610.\n"
        "КАМЕРЫ: 50 + 5 + 2 МП; фронтальная 13 МП.\n"
        "АККУМУЛЯТОР: 5 000 мА·ч, зарядка 25 Вт.\n"
        "ПАМЯТЬ: 4/128, 6/128 и 8/256 ГБ.\n"
        "ОСОБЕННОСТИ: защита IP64, поддержка microSD.\n"
        "Яркий Super AMOLED-дисплей и универсальная камера для ежедневного использования."
    ),
    ("Samsung", "Galaxy A17"): (
        "ЭКРАН: 6,7″ Super AMOLED, FHD+, 90 Гц.\n"
        "ПРОЦЕССОР: 8-ядерный Exynos или MediaTek — зависит от версии 4G/5G.\n"
        "КАМЕРЫ: 50 МП с оптической стабилизацией + 5 МП ультраширокая + 2 МП макро; фронтальная 13 МП.\n"
        "АККУМУЛЯТОР: 5 000 мА·ч, зарядка 25 Вт.\n"
        "ПАМЯТЬ: варианты 4/128, 6/128 и 8/256 ГБ.\n"
        "ОСОБЕННОСТИ: IP54, длительная программная поддержка.\n"
        "Сбалансированная модель с AMOLED-экраном и оптической стабилизацией основной камеры."
    ),
    ("HONOR", "X9d"): (
        "ЭКРАН: 6,79″ AMOLED, 120 Гц.\n"
        "ПРОЦЕССОР: Snapdragon 6 Gen 4.\n"
        "КАМЕРЫ: основная 108 МП с OIS; фронтальная 16 МП.\n"
        "АККУМУЛЯТОР: 8 300 мА·ч, HONOR SuperCharge 66 Вт.\n"
        "ПАМЯТЬ: 8/256 или 12/256 ГБ.\n"
        "ОСОБЕННОСТИ: 5G, NFC, усиленная защита корпуса.\n"
        "Выбор для тех, кому важны автономность, крупный экран и детализированные снимки."
    ),
    ("HONOR", "X8c"): (
        "ЭКРАН: 6,7″ AMOLED, FHD+, 120 Гц.\n"
        "ПРОЦЕССОР: Qualcomm Snapdragon 685.\n"
        "КАМЕРЫ: основная 108 МП + 5 МП ультраширокая; фронтальная 50 МП.\n"
        "АККУМУЛЯТОР: 5 000 мА·ч, зарядка 35 Вт.\n"
        "ПАМЯТЬ: 6/128, 8/128 и 8/256 ГБ.\n"
        "ОСОБЕННОСТИ: IP64, NFC, MagicOS 9 на Android 15.\n"
        "Тонкий смартфон с плавным AMOLED-экраном и камерой высокого разрешения."
    ),
    ("Xiaomi", "Redmi Note 15 Pro"): (
        "ЭКРАН: 6,77″ AMOLED, 120 Гц.\n"
        "ПРОЦЕССОР: MediaTek Helio G200-Ultra (версия 4G).\n"
        "КАМЕРЫ: основная 200 МП с OIS + 8 МП ультраширокая; фронтальная 32 МП.\n"
        "АККУМУЛЯТОР: 6 500 мА·ч, зарядка 45 Вт.\n"
        "ПАМЯТЬ: 8/256 и 12/512 ГБ.\n"
        "ОСОБЕННОСТИ: IP65, AMOLED 120 Гц; NFC зависит от региона.\n"
        "Модель с акцентом на фотосъёмку, яркий экран и быструю зарядку."
    ),
    ("Apple", "iPhone 14"): (
        "ЭКРАН: 6,1″ Super Retina XDR OLED.\n"
        "ПРОЦЕССОР: Apple A15 Bionic.\n"
        "КАМЕРЫ: основная система 12 + 12 МП; фронтальная TrueDepth 12 МП.\n"
        "ПАМЯТЬ: 128 или 256 ГБ.\n"
        "СВЯЗЬ И ЗАЩИТА: 5G, Face ID, MagSafe, IP68.\n"
        "ПОРТ: Lightning.\n"
        "Компактный iPhone с OLED-дисплеем, надёжной производительностью и качественной видеосъёмкой."
    ),
    ("Apple", "iPhone 15"): (
        "ЭКРАН: 6,1″ Super Retina XDR OLED с Dynamic Island.\n"
        "ПРОЦЕССОР: Apple A16 Bionic.\n"
        "КАМЕРЫ: основная 48 МП + 12 МП; фронтальная 12 МП.\n"
        "ПАМЯТЬ: 128, 256 или 512 ГБ.\n"
        "СВЯЗЬ И ЗАЩИТА: 5G, Face ID, IP68.\n"
        "ПОРТ: USB-C.\n"
        "Универсальный iPhone с камерой 48 МП, Dynamic Island и удобной зарядкой USB-C."
    ),
    ("Apple", "iPhone 16"): (
        "ЭКРАН: 6,1″ Super Retina XDR OLED с Dynamic Island.\n"
        "ПРОЦЕССОР: Apple A18.\n"
        "КАМЕРЫ: Fusion 48 МП + ультраширокая 12 МП; фронтальная 12 МП.\n"
        "ПАМЯТЬ: 128 или 256 ГБ.\n"
        "УПРАВЛЕНИЕ: Action Button и Camera Control.\n"
        "СВЯЗЬ И ЗАЩИТА: 5G, Face ID, USB-C, IP68.\n"
        "Быстрый iPhone с улучшенной системой камер и удобными элементами управления."
    ),
    ("Apple", "iPhone 16 Pro"): (
        "ЭКРАН: 6,3″ Super Retina XDR OLED ProMotion, до 120 Гц.\n"
        "ПРОЦЕССОР: Apple A18 Pro.\n"
        "КАМЕРЫ: 48 МП Fusion + 48 МП Ultra Wide + 12 МП Telephoto с 5× оптическим зумом; фронтальная 12 МП.\n"
        "ПАМЯТЬ: 128, 256, 512 ГБ или 1 ТБ.\n"
        "КОРПУС: титан. СВЯЗЬ: 5G, Face ID, USB-C. ЗАЩИТА: IP68.\n"
        "Профессиональная система камер и высокая производительность для фото, видео и работы."
    ),
    ("Apple", "iPhone 16 Pro Max"): (
        "ЭКРАН: 6,9″ Super Retina XDR OLED ProMotion, до 120 Гц.\n"
        "ПРОЦЕССОР: Apple A18 Pro.\n"
        "КАМЕРЫ: 48 МП Fusion + 48 МП Ultra Wide + 12 МП Telephoto с 5× оптическим зумом; фронтальная 12 МП.\n"
        "ПАМЯТЬ: 256, 512 ГБ или 1 ТБ.\n"
        "КОРПУС: титан. СВЯЗЬ: 5G, Face ID, USB-C. ЗАЩИТА: IP68.\n"
        "Большой Pro-дисплей, продвинутая камера и длительная автономная работа."
    ),
    ("Apple", "iPhone 17"): (
        "ЭКРАН: 6,3″ Super Retina XDR OLED ProMotion, до 120 Гц.\n"
        "ПРОЦЕССОР: Apple A19.\n"
        "КАМЕРЫ: двойная система 48 + 48 МП; фронтальная 18 МП Center Stage.\n"
        "ПАМЯТЬ: 256 или 512 ГБ.\n"
        "СВЯЗЬ И ЗАЩИТА: 5G, Face ID, USB-C, IP68.\n"
        "Яркий экран с высокой частотой обновления и универсальная камера для фото и видео."
    ),
    ("Apple", "iPhone 17 Pro"): (
        "ЭКРАН: 6,3″ Super Retina XDR OLED ProMotion, до 120 Гц.\n"
        "ПРОЦЕССОР: Apple A19 Pro.\n"
        "КАМЕРЫ: три модуля по 48 МП; фронтальная 18 МП Center Stage.\n"
        "ПАМЯТЬ: 256, 512 ГБ или 1 ТБ.\n"
        "КОРПУС: алюминиевый unibody. СВЯЗЬ: 5G, Wi-Fi 7, USB-C. ЗАЩИТА: IP68.\n"
        "Флагманский компактный Pro с профессиональной камерой и высокой производительностью."
    ),
    ("Apple", "iPhone 17 Pro Max"): (
        "ЭКРАН: 6,9″ Super Retina XDR OLED ProMotion, до 120 Гц.\n"
        "ПРОЦЕССОР: Apple A19 Pro.\n"
        "КАМЕРЫ: три модуля по 48 МП; фронтальная 18 МП Center Stage.\n"
        "ПАМЯТЬ: 256, 512 ГБ, 1 ТБ или 2 ТБ.\n"
        "КОРПУС: алюминиевый unibody. СВЯЗЬ: 5G, Wi-Fi 7, USB-C. ЗАЩИТА: IP68.\n"
        "Максимальный экран и расширенные возможности камеры в линейке iPhone 17 Pro."
    ),
}

NEW_CATALOG = [
    {
        "brand": "Apple", "model": "iPhone 18 Pro",
        "description": (
            "ЭКРАН: 6,3″ Super Retina XDR OLED ProMotion, до 120 Гц.\n"
            "ПРОЦЕССОР: Apple A20 Pro.\n"
            "КАМЕРЫ: 48 МП Pro Fusion; основная камера с переменной диафрагмой; фронтальная камера Center Stage.\n"
            "ПАМЯТЬ: 256 или 512 ГБ.\n"
            "КОРПУС: алюминиевый unibody, Ceramic Shield 2.\n"
            "СВЯЗЬ И ЗАЩИТА: 5G, Wi-Fi 7, Face ID, USB-C, IP68.\n"
            "Флагманский iPhone для профессиональной съёмки, высокой скорости и плавного изображения."
        ),
        "image": "https://digitalzone.qa/cdn/shop/files/Shop_Apple_iPhone_18_Pro_12GB_256GB_6.3_Display_A20_Pro_Chip_5G_Smartphone.png?crop=center&height=1620&v=1789461534&width=2160",
        "gallery": [
            "https://digitalzone.qa/cdn/shop/files/Shop_Apple_iPhone_18_Pro_12GB_256GB_6.3_Display_A20_Pro_Chip_5G_Smartphone.png?crop=center&height=1620&v=1789461534&width=2160",
            "https://absolutecomputer.com.np/media/images/p/1390/imagesp1390images-1-cc711fb9-1-df1f7ac3.webp",
        ],
        "colors": ["Black", "Silver", "Glacier", "Burgundy"],
        "variants": [(256, 18753000), (512, 22183000)],
        "ram": 12,
    },
    {
        "brand": "Apple", "model": "iPhone 18 Pro Max",
        "description": (
            "ЭКРАН: 6,9″ Super Retina XDR OLED ProMotion, до 120 Гц.\n"
            "ПРОЦЕССОР: Apple A20 Pro.\n"
            "КАМЕРЫ: 48 МП Pro Fusion; основная камера с переменной диафрагмой; фронтальная камера Center Stage.\n"
            "ПАМЯТЬ: 256, 512 ГБ или 1 ТБ.\n"
            "КОРПУС: алюминиевый unibody, Ceramic Shield 2.\n"
            "СВЯЗЬ И ЗАЩИТА: 5G, Wi-Fi 7, Face ID, USB-C, IP68.\n"
            "Большой дисплей, профессиональная система камер и увеличенное время воспроизведения видео."
        ),
        "image": "https://absolutecomputer.com.np/media/images/p/1390/imagesp1390images-1-cc711fb9-1-df1f7ac3.webp",
        "gallery": [
            "https://absolutecomputer.com.np/media/images/p/1390/imagesp1390images-1-cc711fb9-1-df1f7ac3.webp",
            "https://digitalzone.qa/cdn/shop/files/Shop_Apple_iPhone_18_Pro_12GB_256GB_6.3_Display_A20_Pro_Chip_5G_Smartphone.png?crop=center&height=1620&v=1789461534&width=2160",
        ],
        "colors": ["Black", "Silver", "Glacier", "Burgundy"],
        "variants": [(256, 20223000), (512, 24365000), (1024, 30858000)],
        "ram": 12,
    },
    {
        "brand": "Samsung", "model": "Galaxy S26 Ultra",
        "description": (
            "ЭКРАН: 6,9″ QHD+ Dynamic AMOLED 2X, адаптивная частота 1–120 Гц.\n"
            "ПРОЦЕССОР: Snapdragon 8 Elite Gen 5 for Galaxy.\n"
            "КАМЕРЫ: 200 МП основная + 50 МП ультраширокая + 50 МП телефото 5× + 10 МП телефото 3×; фронтальная 12 МП.\n"
            "АККУМУЛЯТОР: 5 000 мА·ч, проводная зарядка до 60 Вт.\n"
            "ПАМЯТЬ: 12/256 ГБ, 12/512 ГБ или 16 ГБ/1 ТБ.\n"
            "ОСОБЕННОСТИ: встроенный S Pen, 5G, NFC, IP68.\n"
            "Флагман Samsung с мощным зумом, большим дисплеем и встроенным стилусом."
        ),
        "image": "https://kontakt.az/media/catalog/product/cache/fbd42596869cc4deb59edfc1ed742a64/t/m/tm-dg-sbp-1105-sm-4072_1.png",
        "gallery": [
            "https://kontakt.az/media/catalog/product/cache/fbd42596869cc4deb59edfc1ed742a64/t/m/tm-dg-sbp-1105-sm-4072_1.png",
            "https://www.techspecs.info/uploads/SAMSUNG_GALAXY_S26_ULTRA_5_G_97c101e48e.png",
        ],
        "colors": ["White", "Black", "Cobalt Violet", "Sky Blue"],
        "variants": [(256, 13399000)],
        "ram": 12,
    },
    {
        "brand": "Xiaomi", "model": "Redmi Note 17 Pro 5G",
        "description": (
            "ЭКРАН: 6,83″ 1.5K CrystalRes AMOLED, до 120 Гц.\n"
            "ПРОЦЕССОР: Snapdragon 6s Gen 4, 4 нм.\n"
            "КАМЕРЫ: основная 50 МП с OIS + 8 МП ультраширокая; фронтальная 16 МП.\n"
            "АККУМУЛЯТОР: 8 340 мА·ч, зарядка 67 Вт.\n"
            "ПАМЯТЬ: 6/128 или 8/256 ГБ.\n"
            "ОСОБЕННОСТИ: 5G, HyperOS 3, IP66/IP68/IP69/IP69K, Gorilla Glass Victus 2.\n"
            "Надёжный смартфон с ярким экраном, большой батареей и защитой от воды и пыли."
        ),
        "image": "https://www.xiaomistore.pt/cdn/shop/files/redmi-note-pro-17-5g.png?v=1787843861&width=1200",
        "gallery": [
            "https://www.xiaomistore.pt/cdn/shop/files/redmi-note-pro-17-5g.png?v=1787843861&width=1200",
            "https://cdn.nieuwemobiel.nl/media/xiaomi/xiaomi-redmi-note-17-pro-5g-1x1-ac2eab50.webp",
        ],
        "colors": ["Sky Blue", "Satin Orange", "Purple", "Black"],
        "variants": [(128, 3998000), (256, 4799000)],
        "ram": 8,
    },
]

def upgrade():
    conn = op.get_bind()
    products = sa.table(
        "products",
        sa.column("id", sa.Integer), sa.column("brand", sa.String),
        sa.column("model", sa.String), sa.column("description", sa.Text),
        sa.column("condition", sa.String), sa.column("image_url", sa.String),
        sa.column("gallery_images", sa.JSON), sa.column("is_active", sa.Boolean),
    )
    variants = sa.table(
        "product_variants",
        sa.column("id", sa.Integer), sa.column("product_id", sa.Integer),
        sa.column("color", sa.String), sa.column("storage_gb", sa.Integer),
        sa.column("ram_gb", sa.Integer), sa.column("price_uzs", sa.Numeric(14, 2)),
    )

    # Rewrite every existing product description in a consistent, readable format.
    for (brand, model), description in DESCRIPTIONS.items():
        conn.execute(products.update().where(
            products.c.brand == brand, products.c.model == model
        ).values(description=description))

    # Update comparable entry-level configurations to 100,000 UZS below local references.
    # Color variants of the same configuration receive the same price.
    benchmark_prices = {
        ("Xiaomi", "Redmi 17", 128): 2019000,
        ("Xiaomi", "Redmi Note 17", 256): 2398000,
        ("Samsung", "Galaxy A18", 128): 2415000,
        ("Samsung", "Galaxy A17", 128): 2249000,
        ("HONOR", "X9d", 256): 4299000,
        ("Xiaomi", "Redmi Note 15 Pro", 256): 3478000,
        ("Apple", "iPhone 14", 128): 5999000,
        ("Apple", "iPhone 15", 128): 6788000,
        ("Apple", "iPhone 16", 128): 10369000,
        ("Apple", "iPhone 16 Pro Max", 256): 16078000,
        ("Apple", "iPhone 17", 256): 12156000,
        ("Apple", "iPhone 17 Pro", 256): 16099000,
        ("Apple", "iPhone 17 Pro Max", 256): 16356000,
    }
    for (brand, model, storage), price in benchmark_prices.items():
        pid = conn.execute(sa.select(products.c.id).where(
            products.c.brand == brand, products.c.model == model
        )).scalar_one_or_none()
        if pid is not None:
            conn.execute(variants.update().where(
                variants.c.product_id == pid, variants.c.storage_gb == storage
            ).values(price_uzs=price))

    # Add current models once, without duplicating products on repeated deployments.
    for item in NEW_CATALOG:
        pid = conn.execute(sa.select(products.c.id).where(
            products.c.brand == item["brand"], products.c.model == item["model"]
        )).scalar_one_or_none()
        if pid is None:
            pid = conn.execute(products.insert().values(
                brand=item["brand"], model=item["model"],
                description=item["description"], condition="new",
                image_url=item["image"], gallery_images=item["gallery"],
                is_active=True,
            ).returning(products.c.id)).scalar_one()
        else:
            conn.execute(products.update().where(products.c.id == pid).values(
                description=item["description"], image_url=item["image"],
                gallery_images=item["gallery"], is_active=True,
            ))
        for color in item["colors"]:
            for storage, price in item["variants"]:
                exists = conn.execute(sa.select(variants.c.id).where(
                    variants.c.product_id == pid, variants.c.color == color,
                    variants.c.storage_gb == storage,
                )).first()
                if not exists:
                    ram = item["ram"]
                    if item["brand"] == "Xiaomi" and storage == 128:
                        ram = 6
                    conn.execute(variants.insert().values(
                        product_id=pid, color=color, storage_gb=storage,
                        ram_gb=ram, price_uzs=price,
                    ))

def downgrade():
    # Catalog content and market prices are intentionally not reverted.
    pass
