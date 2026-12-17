"""Expand the active phone catalog and assign one consistent color-lineup image per model."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0022"
down_revision = "20261217_0021"
branch_labels = None
depends_on = None


PHOTO_URLS = {
    ("Apple", "iPhone 14"): "https://images.macrumors.com/article-new/2023/03/Apple-iPhone-14-color-lineup.jpg",
    ("Apple", "iPhone 15"): "https://cdsassets.apple.com/live/7WUAS350/images/tech-specs/iphone_15_hero.png",
    ("Apple", "iPhone 16"): "https://iphone-tricks.de/files/2024/09/iphone-16-farben.jpg",
    ("Apple", "iPhone 16 Pro"): "https://cdn.auchan.fr/media/A0220240806000411797SECONDARY3_0x0/B2CD/?fit=pad&format=rw&height=2048&quality=75&width=2048",
    ("Apple", "iPhone 16 Pro Max"): "https://cdn.auchan.fr/media/A0220240806000411797SECONDARY3_0x0/B2CD/?fit=pad&format=rw&height=2048&quality=75&width=2048",
    ("Apple", "iPhone 17"): "https://media.rueducommerce.fr/ld/products/00/06/27/51/LD0006275152_0006275178.jpg",
    ("Apple", "iPhone 17 Pro"): "https://shopinpex.com/cdn/shop/files/87b9ed4f3a58ec4ed7e416667950d133.jpg?v=1758438569&width=4000",
    ("Apple", "iPhone 17 Pro Max"): "https://shopinpex.com/cdn/shop/files/87b9ed4f3a58ec4ed7e416667950d133.jpg?v=1758438569&width=4000",
    ("Apple", "iPhone 18 Pro"): "https://www.megazap.fr/photo/art/grande/97986360-68221079.jpg?v=1789053551",
    ("Apple", "iPhone 18 Pro Max"): "https://www.megazap.fr/photo/art/grande/97986360-68221079.jpg?v=1789053551",
    ("Samsung", "Galaxy A18"): "https://gagadget.com/media/uploads2/samsunggalaxya1807.jpg",
    ("Samsung", "Galaxy A17"): "https://i.ebayimg.com/images/g/PBoAAeSwadloyM2r/s-l1200.png",
    ("Samsung", "Galaxy S26 Ultra"): "https://media.4rgos.it/i/Argos/7954609_R_Z002A",
    ("Samsung", "Galaxy A57 5G"): "https://images.samsung.com.cn/is/image/samsung/assets/cn/smartphones/galaxy-a57/buy/kv3_mo.jpg?imbypass=true",
    ("Samsung", "Galaxy A37 5G"): "https://media.dinomarket.com/docs/imgTD/2026-03/DM_4303A1D49F57E226B739F4B0B3DC74BD_310326150304_xl.jpg",
    ("Samsung", "Galaxy A27 5G"): "https://res.plaisio.gr/c_limit%2Cf_auto%2Cw_2048%2Cq_75/d_Shared%3ANotFound%3Aproduct-notfound.jpg/Shared/Product/Images/5182786_1.jpg",
    ("Xiaomi", "Redmi 17"): "https://www.presse-citron.net/app/uploads/2026/09/Redmi-17-4G.jpeg",
    ("Xiaomi", "Redmi Note 17"): "https://imgs.sector.sk/files/novinky/0/2026/8-27-14-42-20/xiaomi-predstavilo-redmi-note-331235-2587396.jpg",
    ("Xiaomi", "Redmi Note 15 Pro"): "https://cdn.3dnews.ru/assets/external/illustrations/2025/08/21/1128033/Redmi-Note-15-Pro-.jpg",
    ("Xiaomi", "Redmi Note 17 Pro 5G"): "https://images.cdon.com/images/f_auto/t_600x600/cdon-prod/7fcadc2395e2454b/55c34fa9c5b6/redmi-note-17-pro-5g-smartphone-8512-go-batteri-8340-mah-svart",
    ("Xiaomi", "Redmi Note 17 Pro Max 5G"): "https://down-br.img.susercontent.com/file/sg-11134201-8259t-mso821iji8si0d",
    ("HONOR", "X9d"): "https://shop.urbanrepublic.com.my/cdn/shop/files/x9d.005.png?v=1758598606",
    ("HONOR", "X8e"): "https://www.honor.com/content/dam/honor/global/products/smartphone/honor-x8e/images/kv/honor-x8e-kv.png",
    ("HONOR", "X9e Pro"): "https://shop.urbanrepublic.com.my/cdn/shop/files/AllthePDP2.001_c9dce0cb-32ff-479b-819b-08aa9e58633e.jpg?v=1790067149&width=1426",
}

NEW_MODELS = [
    {
        "brand": "Samsung",
        "model": "Galaxy A57 5G",
        "description": "ЭКРАН: 6,7″ FHD+ Super AMOLED Plus, 120 Гц.\nПРОЦЕССОР: Samsung Exynos 1680.\nКАМЕРЫ: 50 МП с OIS + 12 МП ультраширокая + 5 МП макро; фронтальная 12 МП.\nАККУМУЛЯТОР: 5000 мА·ч, зарядка 45 Вт.\nСВЯЗЬ: 5G, NFC, защита IP68.\nПАМЯТЬ: 128 или 256 ГБ.",
        "colors": ["Awesome Navy", "Awesome Gray", "Awesome Icyblue", "Awesome Lilac"],
        "configs": [(128, 8, 5890000), (256, 8, 6390000)],
    },
    {
        "brand": "Samsung",
        "model": "Galaxy A37 5G",
        "description": "ЭКРАН: 6,7″ FHD+ Super AMOLED, 120 Гц.\nПРОЦЕССОР: Samsung Exynos 1480.\nКАМЕРЫ: 50 МП с OIS + 8 МП ультраширокая + 5 МП макро; фронтальная 12 МП.\nАККУМУЛЯТОР: 5000 мА·ч, зарядка 45 Вт.\nСВЯЗЬ: 5G, NFC, защита IP68.\nПАМЯТЬ: 128 или 256 ГБ.",
        "colors": ["Awesome Lavender", "Awesome White", "Awesome Graygreen", "Awesome Charcoal"],
        "configs": [(128, 6, 4390000), (256, 8, 4890000)],
    },
    {
        "brand": "Samsung",
        "model": "Galaxy A27 5G",
        "description": "ЭКРАН: 6,7″ FHD+ Super AMOLED, 120 Гц.\nПРОЦЕССОР: Qualcomm Snapdragon 6 Gen 3.\nКАМЕРЫ: 50 МП с OIS + 5 МП ультраширокая + 2 МП макро; фронтальная 12 МП.\nАККУМУЛЯТОР: 5000 мА·ч, зарядка 25 Вт.\nСВЯЗЬ: 5G, NFC.\nПАМЯТЬ: 128 или 256 ГБ.",
        "colors": ["Black", "Dark Blue", "Light Pink"],
        "configs": [(128, 6, 3590000), (256, 8, 3990000)],
    },
    {
        "brand": "Xiaomi",
        "model": "Redmi Note 17 Pro Max 5G",
        "description": "ЭКРАН: 6,83″ 1.5K AMOLED, высокая частота обновления.\nПРОЦЕССОР: Qualcomm Snapdragon 6 Gen 5.\nКАМЕРА: система AI Ultra-Clear с оптической стабилизацией.\nАККУМУЛЯТОР: 10 000 мА·ч, HyperCharge 100 Вт.\nЗАЩИТА: IP66/IP68/IP69/IP69K.\nПАМЯТЬ: 256 или 512 ГБ.",
        "colors": ["Black", "Green", "Purple", "Cloud Blush"],
        "configs": [(256, 8, 5890000), (512, 8, 6290000)],
    },
    {
        "brand": "HONOR",
        "model": "X9e Pro",
        "description": "ЭКРАН: 6,8″ AMOLED, разрешение 2788×1280.\nПРОЦЕССОР: Qualcomm Snapdragon 6 Gen 5.\nКАМЕРА: 108 МП с OIS; фронтальная 16 МП.\nАККУМУЛЯТОР: 11 000 мА·ч, HONOR SuperCharge 80 Вт.\nЗАЩИТА: IP69K и усиленный корпус.\nПАМЯТЬ: 256 ГБ.",
        "colors": ["Deep Purple", "Midnight Black", "Dawn Gold", "Reddish Brown"],
        "configs": [(256, 6, 5290000), (256, 8, 6090000)],
    },
]


def upgrade():
    bind = op.get_bind()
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
        sa.column("id", sa.Integer),
        sa.column("product_id", sa.Integer),
        sa.column("color", sa.String(50)),
        sa.column("storage_gb", sa.Integer),
        sa.column("ram_gb", sa.Integer),
        sa.column("price_uzs", sa.Numeric(14, 2)),
    )

    # Restore one model-level color-lineup photo for every existing product.
    for (brand, model), url in PHOTO_URLS.items():
        bind.execute(
            products.update()
            .where(products.c.brand == brand, products.c.model == model)
            .values(image_url=url, gallery_images=[url])
        )

    # Align the X8e color names with the currently listed regional finishes.
    x8e_id = bind.execute(
        sa.select(products.c.id).where(products.c.brand == "HONOR", products.c.model == "X8e")
    ).scalar_one_or_none()
    if x8e_id is not None:
        bind.execute(
            variants.update()
            .where(variants.c.product_id == x8e_id, variants.c.color == "Black")
            .values(color="Velvet Black")
        )
        bind.execute(
            variants.update()
            .where(variants.c.product_id == x8e_id, variants.c.color == "Silver")
            .values(color="Desert Gold")
        )
        bind.execute(
            variants.update()
            .where(variants.c.product_id == x8e_id, variants.c.color == "Blue")
            .values(color="Sunrise Orange")
        )

    # Add verified current models without replacing existing products or their stock data.
    for item in NEW_MODELS:
        product_id = bind.execute(
            sa.select(products.c.id).where(
                products.c.brand == item["brand"], products.c.model == item["model"]
            )
        ).scalar_one_or_none()
        url = PHOTO_URLS[(item["brand"], item["model"])]
        if product_id is None:
            bind.execute(
                products.insert().values(
                    brand=item["brand"],
                    model=item["model"],
                    description=item["description"],
                    condition="new",
                    image_url=url,
                    gallery_images=[url],
                    is_active=True,
                )
            )
            product_id = bind.execute(
                sa.select(products.c.id).where(
                    products.c.brand == item["brand"], products.c.model == item["model"]
                )
            ).scalar_one()
        else:
            bind.execute(
                products.update()
                .where(products.c.id == product_id)
                .values(image_url=url, gallery_images=[url])
            )

        existing = {
            (row.color, row.storage_gb, row.ram_gb)
            for row in bind.execute(
                sa.select(variants.c.color, variants.c.storage_gb, variants.c.ram_gb)
                .where(variants.c.product_id == product_id)
            )
        }
        for color in item["colors"]:
            for storage_gb, ram_gb, price_uzs in item["configs"]:
                if (color, storage_gb, ram_gb) not in existing:
                    bind.execute(
                        variants.insert().values(
                            product_id=product_id,
                            color=color,
                            storage_gb=storage_gb,
                            ram_gb=ram_gb,
                            price_uzs=price_uzs,
                        )
                    )


def downgrade():
    # Keep catalog products and photo URLs; these are content additions, not schema changes.
    pass
