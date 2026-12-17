"""Add product photo galleries and seed the initial phone catalogue."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0004"
down_revision = "20261217_0003"
branch_labels = None
depends_on = None

CATALOG = [
    {
        "brand": "Xiaomi", "model": "Redmi 17",
        "description": "Практичный смартфон на каждый день. Большой экран 6.9″, батарея 7500 мА·ч, основная камера 50 МП. Глобальная версия.",
        "image": "https://imagedelivery.net/JAV112JY973Crznn4xb8Sg/903a8a51-778d-41a1-4f44-a03542b0bf00/public",
        "gallery": ["https://imagedelivery.net/JAV112JY973Crznn4xb8Sg/903a8a51-778d-41a1-4f44-a03542b0bf00/public"],
        "variants": [
            ("Black",128,4,2220000),("Blue",128,4,2250000),("Silver",128,4,2250000),
            ("Black",256,8,2590000),("Blue",256,8,2620000),("Silver",256,8,2620000),
        ],
    },
    {
        "brand": "Xiaomi", "model": "Redmi Note 17",
        "description": "Яркий AMOLED-дисплей, камера 50 МП, ёмкая батарея и быстрая зарядка. Глобальная версия.",
        "image": "https://i02.appmifile.com/725_operator_sg/04/08/2026/22b68d5116f540f737ad724252118f5b.png",
        "gallery": ["https://i02.appmifile.com/725_operator_sg/04/08/2026/22b68d5116f540f737ad724252118f5b.png"],
        "variants": [
            ("Black",256,6,2590000),("Mint Green",256,6,2620000),("Star Purple",256,6,2620000),
            ("Black",256,8,2790000),("Mint Green",256,8,2820000),("Star Purple",256,8,2820000),
        ],
    },
    {
        "brand": "Samsung", "model": "Galaxy A18",
        "description": "6.7″ Super AMOLED 90 Гц, камера 50+5+2 МП, аккумулятор 5000 мА·ч, защита IP64.",
        "image": "https://gagadget.com/media/uploads2/samsunggalaxya1807.jpg",
        "gallery": ["https://gagadget.com/media/uploads2/samsunggalaxya1807.jpg"],
        "variants": [
            ("Black",128,4,2450000),("Silver",128,4,2480000),("Light Blue",128,4,2480000),
            ("Black",128,6,2630000),("Silver",128,6,2660000),("Light Blue",128,6,2660000),
            ("Black",256,8,2890000),("Silver",256,8,2920000),("Light Blue",256,8,2920000),
        ],
    },
    {
        "brand": "Samsung", "model": "Galaxy A17",
        "description": "6.7″ Super AMOLED 90 Гц, основная камера 50 МП с OIS, аккумулятор 5000 мА·ч.",
        "image": "https://www.mediaexpert.pl/media/cache/resolve/filemanager_original/images/descriptions/images/80/8021261/storage_app_materialy_do_opisow_2088888_assets/design_960lte.jpg",
        "gallery": ["https://www.mediaexpert.pl/media/cache/resolve/filemanager_original/images/descriptions/images/80/8021261/storage_app_materialy_do_opisow_2088888_assets/design_960lte.jpg"],
        "variants": [
            ("Black",128,4,2290000),("Light Blue",128,4,2320000),("Gray",128,4,2320000),
            ("Black",128,6,2490000),("Light Blue",128,6,2520000),("Gray",128,6,2520000),
            ("Black",256,8,2790000),("Light Blue",256,8,2820000),("Gray",256,8,2820000),
        ],
    },
    {
        "brand": "HONOR", "model": "X9d",
        "description": "Прочный корпус, AMOLED 120 Гц, камера 108 МП, аккумулятор 8300 мА·ч. Конфигурации 256 ГБ.",
        "image": "https://shop.urbanrepublic.com.my/cdn/shop/files/x9d.005.png?v=1758598606",
        "gallery": ["https://shop.urbanrepublic.com.my/cdn/shop/files/x9d.005.png?v=1758598606"],
        "variants": [
            ("Midnight Black",256,8,4890000),("Sunrise Gold",256,8,4920000),
            ("Forest Green",256,8,4920000),("Reddish Brown",256,8,4920000),
            ("Midnight Black",256,12,5290000),("Sunrise Gold",256,12,5320000),
            ("Forest Green",256,12,5320000),("Reddish Brown",256,12,5320000),
        ],
    },
    {
        "brand": "HONOR", "model": "X8e",
        "description": "Тонкий смартфон с AMOLED-экраном, камерой высокого разрешения и аккумулятором на весь день.",
        "image": "https://www.honor.com/content/dam/honor/global/products/smartphone/honor-x8e/images/kv/honor-x8e-kv.png",
        "gallery": ["https://www.honor.com/content/dam/honor/global/products/smartphone/honor-x8e/images/kv/honor-x8e-kv.png"],
        "variants": [
            ("Black",128,6,3020000),("Silver",128,6,3050000),("Blue",128,6,3050000),
            ("Black",256,6,3290000),("Silver",256,6,3320000),("Blue",256,6,3320000),
        ],
    },
    {
        "brand": "Xiaomi", "model": "Redmi Note 15 Pro",
        "description": "AMOLED 120 Гц, основная камера 200 МП с OIS, быстрая зарядка. Глобальная версия 4G.",
        "image": "https://img.diylooks.com/upload/store/detail_raw/MPH2221_B1.jpg",
        "gallery": ["https://img.diylooks.com/upload/store/detail_raw/MPH2221_B1.jpg"],
        "variants": [
            ("Black",256,8,3490000),("Light Blue",256,8,3520000),("Gold",256,8,3520000),
            ("Black",512,12,3890000),("Light Blue",512,12,3920000),("Gold",512,12,3920000),
        ],
    },
    {
        "brand": "Apple", "model": "iPhone 14",
        "description": "6.1″ Super Retina XDR OLED, A15 Bionic, двойная камера 12 МП, защита IP68.",
        "image": "https://store.storeimages.cdn-apple.com/1/as-images.apple.com/is/refurb-iphone-14-midnight-202404_AV1_GEO_US?.v=YW1wQmFoQ3Nkd2xOYlpST2E3aVorM3laaUZHdGpWQzhPK3Nkb2JQS0NnallFOFUxZHpYallSQlNKUVJQZGNleVgrK3lpcUVIeTNEQjJudkRIaU1uNExrNkxqcEdrM2x6OUZ3Z2JnTllhUU5ONzNmYzJRQlNia3JSVjYrVGtiekk&fmt=jpeg&hei=2000&qlt=90&wid=2000",
        "gallery": ["https://store.storeimages.cdn-apple.com/1/as-images.apple.com/is/refurb-iphone-14-midnight-202404_AV1_GEO_US?.v=YW1wQmFoQ3Nkd2xOYlpST2E3aVorM3laaUZHdGpWQzhPK3Nkb2JQS0NnallFOFUxZHpYallSQlNKUVJQZGNleVgrK3lpcUVIeTNEQjJudkRIaU1uNExrNkxqcEdrM2x6OUZ3Z2JnTllhUU5ONzNmYzJRQlNia3JSVjYrVGtiekk&fmt=jpeg&hei=2000&qlt=90&wid=2000"],
        "variants": [
            ("Midnight",128,6,9350000),("Starlight",128,6,9380000),("Blue",128,6,9380000),
            ("Purple",128,6,9380000),("Product Red",128,6,9380000),("Yellow",128,6,9380000),
            ("Midnight",256,6,10250000),("Starlight",256,6,10280000),("Blue",256,6,10280000),
        ],
    },
    {
        "brand": "Apple", "model": "iPhone 15",
        "description": "6.1″ Super Retina XDR OLED с Dynamic Island, A16 Bionic, камера 48 МП, USB-C, IP68.",
        "image": "https://opis-cdn.tinkoffjournal.ru/mercury/faq-iphone-15-05.0wnzriydruqj..jpg",
        "gallery": [
            "https://www.technodom.kz/_next/image?q=85&url=https%3A%2F%2Fapi.technodom.kz%2Ff3%2Fapi%2Fv1%2Fimages%2F800%2F800%2Fsmartfon_apple_iphone_15_128gb_black_mtp03_274372_3.jpg&w=3840",
            "https://www.technodom.kz/_next/image?q=85&url=https%3A%2F%2Fapi.technodom.kz%2Ff3%2Fapi%2Fv1%2Fimages%2F800%2F800%2Fsmartfon_apple_iphone_15_128gb_blue_mtp43_274375_3.jpg&w=3840",
            "https://www.cloud-storefiles.com/static/35313_1695803878599yo4c4zu.png",
            "https://cdn-shopkit.com/usercontent/icare-market/media/images/ccd3fbc-233042-iphone15_y1_2__2.jpg",
            "https://www.cloud-storefiles.com/static/35314_1695804190npebj0vkfk.png",
        ],
        "variants": [
            ("Black",128,6,8450000),("Blue",128,6,8480000),("Green",128,6,8480000),("Yellow",128,6,8480000),("Pink",128,6,8480000),
            ("Black",256,6,9450000),("Blue",256,6,9480000),("Green",256,6,9480000),("Yellow",256,6,9480000),("Pink",256,6,9480000),
            ("Black",512,6,11250000),("Blue",512,6,11280000),("Green",512,6,11280000),("Yellow",512,6,11280000),("Pink",512,6,11280000),
        ],
    },
    {
        "brand": "Apple", "model": "iPhone 16",
        "description": "6.1″ Super Retina XDR OLED, чип A18, камера 48 МП, Action Button, Camera Control, USB-C.",
        "image": "https://ewscripps.brightspotcdn.com/dims4/default/d356adc/2147483647/strip/true/crop/1162x812%2B0%2B0/resize/1162x812%21/quality/90/?url=http%3A%2F%2Fewscripps-brightspot.s3.amazonaws.com%2F13%2Fe4%2F9affaa3e4c0db23fa82d167fda5d%2Fscreenshot-2024-09-09-at-3-59-55-pm.png",
        "gallery": ["https://ewscripps.brightspotcdn.com/dims4/default/d356adc/2147483647/strip/true/crop/1162x812%2B0%2B0/resize/1162x812%21/quality/90/?url=http%3A%2F%2Fewscripps-brightspot.s3.amazonaws.com%2F13%2Fe4%2F9affaa3e4c0db23fa82d167fda5d%2Fscreenshot-2024-09-09-at-3-59-55-pm.png"],
        "variants": [
            ("Black",128,8,10250000),("White",128,8,10280000),("Pink",128,8,10280000),("Teal",128,8,10280000),("Ultramarine",128,8,10280000),
            ("Black",256,8,11450000),("White",256,8,11480000),("Pink",256,8,11480000),("Teal",256,8,11480000),("Ultramarine",256,8,11480000),
        ],
    },
]

def upgrade():
    op.add_column("products", sa.Column("gallery_images", sa.JSON(), nullable=False, server_default="[]"))
    conn = op.get_bind()
    products = sa.table(
        "products",
        sa.column("id", sa.Integer, primary_key=True), sa.column("brand", sa.String), sa.column("model", sa.String),
        sa.column("description", sa.Text), sa.column("condition", sa.String),
        sa.column("image_url", sa.String), sa.column("gallery_images", sa.JSON),
        sa.column("is_active", sa.Boolean),
    )
    variants = sa.table(
        "product_variants", sa.column("product_id", sa.Integer), sa.column("color", sa.String),
        sa.column("storage_gb", sa.Integer), sa.column("ram_gb", sa.Integer),
        sa.column("price_uzs", sa.Numeric(14, 2)),
    )
    for item in CATALOG:
        existing = conn.execute(sa.select(products.c.id).where(
            products.c.brand == item["brand"], products.c.model == item["model"]
        )).first()
        if existing:
            continue
        result = conn.execute(
            products.insert().values(
                brand=item["brand"], model=item["model"], description=item["description"],
                condition="new", image_url=item["image"], gallery_images=item["gallery"],
                is_active=True,
            ).returning(products.c.id)
        )
        product_id = result.scalar_one()
        conn.execute(variants.insert(), [
            {"product_id": product_id, "color": color, "storage_gb": storage,
             "ram_gb": ram, "price_uzs": price}
            for color, storage, ram, price in item["variants"]
        ])


def downgrade():
    op.drop_column("products", "gallery_images")
