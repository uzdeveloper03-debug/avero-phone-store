"""Add iPhone 16 Pro/Pro Max and iPhone 17 Pro/Pro Max catalog models."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0008"
down_revision = "20261217_0007"
branch_labels = None
depends_on = None


def upgrade():
    conn = op.get_bind()
    products = sa.table(
        "products",
        sa.column("id", sa.Integer),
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
        sa.column("product_id", sa.Integer),
        sa.column("color", sa.String),
        sa.column("storage_gb", sa.Integer),
        sa.column("ram_gb", sa.Integer),
        sa.column("price_uzs", sa.Numeric(14, 2)),
    )

    catalog = [
        {
            "model": "iPhone 16 Pro",
            "description": "6.3″ Super Retina XDR OLED ProMotion 120 Гц; Apple A18 Pro; профессиональная система камер 48 МП Fusion + 48 МП Ultra Wide + 12 МП Telephoto 5×; фронтальная камера 12 МП; корпус из титана; USB‑C, 5G, Face ID, IP68. Цвета: Black Titanium, White Titanium, Natural Titanium, Desert Titanium. Память: 128/256/512 ГБ и 1 ТБ. Цена предварительная; наличие и комплектацию подтверждает менеджер.",
            "colors": ["Black Titanium", "White Titanium", "Natural Titanium", "Desert Titanium"],
            "storages": [(128, 11990000), (256, 12990000), (512, 15490000), (1024, 17990000)],
            "ram": 8,
            "photos": [
                "https://prod-cdn.prod.asbis.io/s3size/el%3At/f%3Awebp/rt%3Afill/w%3A900/plain/s3%3A/cms/product/ca/e3/cae37597b291a66e5e5e9474305f3889/250331120242682014.webp",
                "https://prod-cdn.prod.asbis.io/s3size/el%3At/f%3Awebp/rt%3Afill/w%3A900/plain/s3%3A/cms/product/b0/30/b030685c80010168ffc9493637ee2c5b/250331120242711624.webp",
                "https://prod-cdn.prod.asbis.io/s3size/el%3At/f%3Awebp/rt%3Afill/w%3A900/plain/s3%3A/cms/product/47/03/4703b344b5757d3fccec3aaed827cfd0/250331120242729918.webp",
                "https://prod-cdn.prod.asbis.io/s3size/el%3At/f%3Awebp/rt%3Afill/w%3A900/plain/s3%3A/cms/product/c0/2d/c02dde0e919325957a53333f690e2873/250331120242799924.webp",
            ],
        },
        {
            "model": "iPhone 16 Pro Max",
            "description": "6.9″ Super Retina XDR OLED ProMotion 120 Гц; Apple A18 Pro; камеры 48 МП Fusion + 48 МП Ultra Wide + 12 МП Telephoto 5×; фронтальная камера 12 МП; титановый корпус; USB‑C, 5G, Face ID, IP68. Цвета: Black Titanium, White Titanium, Natural Titanium, Desert Titanium. Память: 256/512 ГБ и 1 ТБ. Цена предварительная; наличие и комплектацию подтверждает менеджер.",
            "colors": ["Black Titanium", "White Titanium", "Natural Titanium", "Desert Titanium"],
            "storages": [(256, 14900000), (512, 16900000), (1024, 19500000)],
            "ram": 8,
            "photos": [
                "https://prod-cdn.prod.asbis.io/s3size/el%3At/f%3Awebp/rt%3Afill/w%3A900/plain/s3%3A/cms/product/12/57/125786f364088a25b912d201a662eb4b/250331120300589869.webp",
                "https://prod-cdn.prod.asbis.io/s3size/el%3At/f%3Awebp/rt%3Afill/w%3A900/plain/s3%3A/cms/product/93/06/93068573c5e93b1ed42f03d5c492b387/250331120300619347.webp",
                "https://prod-cdn.prod.asbis.io/s3size/el%3At/f%3Awebp/rt%3Afill/w%3A900/plain/s3%3A/cms/product/07/38/0738ffb6fb601ed83f6afd28909abf74/250331120300638622.webp",
                "https://prod-cdn.prod.asbis.io/s3size/el%3At/f%3Awebp/rt%3Afill/w%3A900/plain/s3%3A/cms/product/b9/f0/b9f06c7376cc478a009c44fbf708b39f/250331120300694804.webp",
            ],
        },
        {
            "model": "iPhone 17 Pro",
            "description": "6.3″ Super Retina XDR OLED ProMotion 120 Гц; Apple A19 Pro; три основные камеры 48 МП; фронтальная 18 МП Center Stage; алюминиевый unibody-корпус; Wi‑Fi 7, Bluetooth 6, USB‑C, 5G, Face ID, IP68. Цвета: Silver, Deep Blue, Cosmic Orange. Память: 256/512 ГБ и 1 ТБ. Цена предварительная; наличие и комплектацию подтверждает менеджер.",
            "colors": ["Silver", "Deep Blue", "Cosmic Orange"],
            "storages": [(256, 15300000), (512, 17500000), (1024, 20000000)],
            "ram": 12,
            "photos": [
                "https://prod-cdn.prod.asbis.io/s3size/el%3At/rt%3Afill/w%3A900/plain/s3%3A/cms/product/a9/6c/a96c19277c05e15cfeeacee84a370ba0/250915140025661602.webp",
                "https://prod-cdn.prod.asbis.io/s3size/el%3At/rt%3Afill/w%3A900/plain/s3%3A/cms/product/ce/92/ce92f45759e9ae3f89b740ac76991641/250915140025681771.webp",
                "https://prod-cdn.prod.asbis.io/s3size/el%3At/rt%3Afill/w%3A900/plain/s3%3A/cms/product/b4/d4/b4d41565c9b2759816dbcdd7cc78c6f9/250915140025697317.webp",
                "https://prod-cdn.prod.asbis.io/s3size/el%3At/rt%3Afill/w%3A900/plain/s3%3A/cms/product/f4/3c/f43c0457fb6dc95d8cbde81219c0ae66/250915140025724229.webp",
            ],
        },
        {
            "model": "iPhone 17 Pro Max",
            "description": "6.9″ Super Retina XDR OLED ProMotion 120 Гц; Apple A19 Pro; три основные камеры 48 МП; фронтальная 18 МП Center Stage; алюминиевый unibody-корпус; Wi‑Fi 7, Bluetooth 6, USB‑C, 5G, Face ID, IP68. Цвета: Silver, Deep Blue, Cosmic Orange. Память: 256/512 ГБ, 1 ТБ и 2 ТБ. Цена предварительная; наличие и комплектацию подтверждает менеджер.",
            "colors": ["Silver", "Deep Blue", "Cosmic Orange"],
            "storages": [(256, 16200000), (512, 18500000), (1024, 21500000), (2048, 27500000)],
            "ram": 12,
            "photos": [
                "https://prod-cdn.prod.asbis.io/s3size/el%3At/f%3Awebp/rt%3Afill/w%3A900/plain/s3%3A/cms/product/a3/44/a34423b7b08300fde0625964a0130f66/250915140035204152.webp",
                "https://prod-cdn.prod.asbis.io/s3size/el%3At/f%3Awebp/rt%3Afill/w%3A900/plain/s3%3A/cms/product/fd/0c/fd0c3a2ac586503cfa3bdecf1f0a8b9c/250915140035223282.webp",
                "https://prod-cdn.prod.asbis.io/s3size/el%3At/f%3Awebp/rt%3Afill/w%3A900/plain/s3%3A/cms/product/d7/36/d736e36c48727e1118cf0840429d4571/250915140035245690.webp",
                "https://prod-cdn.prod.asbis.io/s3size/el%3At/f%3Awebp/rt%3Afill/w%3A900/plain/s3%3A/cms/product/bb/3a/bb3a998e402de8aa3b6246a47e950de5/250915140035270054.webp",
            ],
        },
    ]

    for item in catalog:
        existing = conn.execute(sa.select(products.c.id).where(
            products.c.brand == "Apple", products.c.model == item["model"]
        )).scalar_one_or_none()
        if existing is not None:
            continue
        conn.execute(products.insert().values(
            brand="Apple", model=item["model"], description=item["description"],
            condition="new", image_url=item["photos"][0],
            gallery_images=item["photos"], is_active=True,
        ))
        product_id = conn.execute(sa.select(products.c.id).where(
            products.c.brand == "Apple", products.c.model == item["model"]
        )).scalar_one()
        conn.execute(variants.insert(), [
            {
                "product_id": product_id, "color": color, "storage_gb": storage,
                "ram_gb": item["ram"], "price_uzs": price,
            }
            for color in item["colors"]
            for storage, price in item["storages"]
        ])


def downgrade():
    conn = op.get_bind()
    products = sa.table(
        "products", sa.column("id", sa.Integer), sa.column("brand", sa.String),
        sa.column("model", sa.String),
    )
    variants = sa.table(
        "product_variants", sa.column("product_id", sa.Integer),
    )
    names = ["iPhone 16 Pro", "iPhone 16 Pro Max", "iPhone 17 Pro", "iPhone 17 Pro Max"]
    ids = list(conn.execute(sa.select(products.c.id).where(
        products.c.brand == "Apple", products.c.model.in_(names)
    )).scalars())
    if ids:
        conn.execute(variants.delete().where(variants.c.product_id.in_(ids)))
        conn.execute(products.delete().where(products.c.id.in_(ids)))
