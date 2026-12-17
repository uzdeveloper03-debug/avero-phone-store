"""Replace unverified X8e entry with HONOR X8c and add per-color product galleries."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0007"
down_revision = "20261217_0006"
branch_labels = None
depends_on = None


def upgrade():
    conn = op.get_bind()
    products = sa.table(
        "products", sa.column("id", sa.Integer), sa.column("brand", sa.String),
        sa.column("model", sa.String), sa.column("description", sa.Text),
        sa.column("image_url", sa.String), sa.column("gallery_images", sa.JSON),
    )
    variants = sa.table(
        "product_variants", sa.column("id", sa.Integer), sa.column("product_id", sa.Integer),
        sa.column("color", sa.String), sa.column("storage_gb", sa.Integer),
        sa.column("ram_gb", sa.Integer), sa.column("price_uzs", sa.Numeric(14, 2)),
    )

    def gallery(brand, model, photos, description):
        conn.execute(products.update().where(
            products.c.brand == brand, products.c.model == model
        ).values(image_url=photos[0], gallery_images=photos, description=description))

    def add_variant_if_missing(pid, color, storage, ram, price):
        found = conn.execute(sa.select(variants.c.id).where(
            variants.c.product_id == pid, variants.c.color == color,
            variants.c.storage_gb == storage, variants.c.ram_gb == ram,
        )).first()
        if not found:
            conn.execute(variants.insert().values(
                product_id=pid, color=color, storage_gb=storage,
                ram_gb=ram, price_uzs=price,
            ))

    # Replace the unverified X8e entry with the officially documented HONOR X8c.
    honor = conn.execute(sa.select(products.c.id).where(
        products.c.brand == "HONOR", products.c.model == "X8e"
    )).scalar_one()
    conn.execute(products.update().where(products.c.id == honor).values(model="X8c"))
    for old, new in (
        ("Velvet Black", "Midnight Black"),
        ("Desert Gold", "Moonlight White"),
        ("Sunrise Orange", "Marrs Green"),
    ):
        conn.execute(variants.update().where(
            variants.c.product_id == honor, variants.c.color == old
        ).values(color=new))
    # X8c has 6/128, 8/128 and 8/256 retail memory configurations.
    conn.execute(variants.update().where(
        variants.c.product_id == honor, variants.c.storage_gb == 256,
        variants.c.ram_gb == 6,
    ).values(ram_gb=8, price_uzs=3420000))
    for color in ("Midnight Black", "Moonlight White", "Marrs Green"):
        add_variant_if_missing(honor, color, 128, 8, 2540000)
    for storage, ram, price in ((128, 6, 2540000), (128, 8, 2540000), (256, 8, 3420000)):
        add_variant_if_missing(honor, "Cloud Purple", storage, ram, price)
    conn.execute(variants.update().where(
        variants.c.product_id == honor, variants.c.storage_gb == 128
    ).values(price_uzs=2540000))
    conn.execute(variants.update().where(
        variants.c.product_id == honor, variants.c.storage_gb == 256
    ).values(price_uzs=3420000))
    gallery(
        "HONOR", "X8c",
        [
            "https://s13emagst.akamaized.net/products/86241/86240160/images/res_94777f4237c30f07a11f7a05769d5212.jpg",
            "https://www.ryans.com/storage/products/main/honor-x8c-8gb-ram-512gb-rom-marrs-green-31748869922.webp",
            "https://bf1af2.akinoncloudcdn.com/products/2025/03/20/355744/704a8d8c-7e52-45e2-9326-1cb23851f513_size3840_cropCenter.jpg",
            "https://www.ryans.com/storage/products/main/honor-x8c-8gb-ram-512gb-rom-cloud-purple-41748928066.webp",
        ],
        "6.7″ AMOLED FHD+ 120 Гц; Qualcomm Snapdragon 685; основная камера 108 МП с OIS + 5 МП ультраширокая; фронтальная камера 50 МП; аккумулятор 5000 мА·ч; HONOR SuperCharge 35 Вт; IP64; NFC; MagicOS 9 на Android 15. Цвета: Midnight Black, Marrs Green, Moonlight White, Cloud Purple. Память: 6/128, 8/128 и 8/256 ГБ."
    )

    # Individual photographs for every iPhone 16 finish.
    gallery(
        "Apple", "iPhone 16",
        [
            "https://gsmbutik.ru/image/catalog/import_files/0c/0c8228ac701f11ef841d00155db5ff28_12803284701f11ef841d00155db5ff28.jpg",
            "https://www.kns.ru/linkpics/apple-iphone-16-256gb-white-myef3hn-a_kod_913861-small.jpg",
            "https://ipeople.ua/image/cache/catalog/iphone/iphone%2016%20plus/Pink/iphone-16-finish-select-202409-6-1inch-pink_AV1%20%281%29-1000x1000.jpeg",
            "https://gsm-store.ru/upload/iblock/3fc/xel3xya6afhdl4uwbe8xvmjvsstxj5e6.jpg",
            "https://www.maxmovil.com/web/image/product.image/6638/image_1024/Apple%20iPhone%2016%20128GB%20Azul%20Ultramar%20%28Ultramarine%29?unique=19c3ba9",
        ],
        "6.1″ Super Retina XDR OLED с Dynamic Island; чип A18; основная камера 48 МП Fusion + 12 МП ультраширокая; Camera Control и Action Button; USB-C; 5G; Face ID; IP68. Цвета Black, White, Pink, Teal, Ultramarine."
    )

    # Individual photographs for every iPhone 17 finish.
    gallery(
        "Apple", "iPhone 17",
        [
            "https://www.afbshop.de/media/c4/f3/g0/1765191634/apple-iphone-17-2025-black-also-smartphone-back.jpg?ts=1765191634",
            "https://kontakt.az/media/catalog/product/cache/f8158826193ba5faa8b862a9bd1eb9e9/t/m/tm-dg-sbp-1105-sm-3695_2.png",
            "https://hifimediastore.com/cdn/shop/files/25893.jpg?v=1758737712",
            "https://api.zextons.co.uk/uploads/products/20251018_085028_Apple_iPhone_17_Sage_2.png",
            "https://cdn.pandashop.md/i/?h=1220&i=%2Fi%2Fproducts%2F276%2F2765287.jpg&w=1220",
        ],
        "6.3″ Super Retina XDR OLED ProMotion 120 Гц; A19; двойная камера 48+48 МП; фронтальная 18 МП Center Stage; USB-C; 5G; Face ID; IP68. Память 256/512 ГБ. Цвета Black, White, Mist Blue, Sage, Lavender."
    )

    # Individual photographs for Redmi Note 15 Pro finishes.
    gallery(
        "Xiaomi", "Redmi Note 15 Pro",
        [
            "https://cdn.comfy.ua/media/catalog/product/cache/5/image/600x/9df78eab33525d08d6e5fb8d27136e95/p/6/p6_black_back.jpg",
            "https://i.mi.ua/media/catalog/product/cache/1/image/710x600/602f0fa2c1f0d1ba5e241f914e856ff9/p/6/p6_blue_back_result.webp",
            "https://www.pomidor.kiev.ua/image/cache/catalog/easyphoto/26763/xiaomi-redmi-note-15-pro-8-256gb-titanium-color-4-700x700.jpg",
        ],
        "6.77″ AMOLED 120 Гц; MediaTek Helio G200-Ultra (4G); основная камера 200 МП с OIS и 8 МП ультраширокая; фронтальная 32 МП; аккумулятор 6500 мА·ч; зарядка 45 Вт; IP65; NFC зависит от региона."
    )

    # Individual photographs for Galaxy A17 finishes.
    gallery(
        "Samsung", "Galaxy A17",
        [
            "https://adashop.ge/_next/image?q=50&url=https%3A%2F%2Fapi.adashop.ge%2Fimages%2Fthumbnails%2F68c354c114e3137ca3e81a87_2.webp&w=3840",
            "https://dwecxxryy5p59.cloudfront.net/catalogs/2/5/6/a/256ac37f2a6b0c35f68ace6845c8080becf02648_imgi_6_bd33c30c1eb90c15ac1d729c9555647d70939f8ce581bd12777e761b0aa54568.jpg",
            "https://eezepc.com/wp-content/uploads/2025/10/samsung2-1.jpg",
        ],
        "6.7″ Super AMOLED FHD+ 90 Гц; процессор зависит от версии 4G/5G; камеры 50 МП OIS + 5 МП ультраширокая + 2 МП макро; фронтальная 13 МП; аккумулятор 5000 мА·ч; зарядка 25 Вт; IP54; до 6 поколений обновлений ОС. Цвета Black, Light Blue, Gray."
    )


def downgrade():
    pass
