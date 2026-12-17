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
        sa.column("brand", sa.String),
        sa.column("model", sa.String),
        sa.column("image_url", sa.String),
        sa.column("gallery_images", sa.JSON),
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

    details = [
        ("Xiaomi", "Redmi 17", "Экран 6.9″ с частотой 120 Гц; основная камера 50 МП; аккумулятор 7500 мА·ч; быстрая зарядка 45 Вт; 4G; USB-C. Глобальная версия."),
        ("Xiaomi", "Redmi Note 17", "AMOLED-дисплей с высокой частотой обновления; основная камера 50 МП; фронтальная камера 16 МП; аккумулятор увеличенной ёмкости; быстрая зарядка; 4G/5G зависит от версии. Уточняйте региональную модификацию."),
        ("Samsung", "Galaxy A18", "6.7″ Super AMOLED FHD+ 90 Гц; Exynos, 8-ядерный; камеры 50+5+2 МП; фронтальная 13 МП; аккумулятор 5000 мА·ч; IP64; поддержка NFC зависит от региона."),
        ("Samsung", "Galaxy A17", "6.7″ Super AMOLED FHD+ 90 Гц; основная камера 50 МП с оптической стабилизацией, 5 МП ультраширокая и 2 МП макро; фронтальная 13 МП; аккумулятор 5000 мА·ч; зарядка 25 Вт."),
        ("HONOR", "X9d", "6.79″ AMOLED 120 Гц; Snapdragon 6 Gen 4; основная камера 108 МП; фронтальная 16 МП; аккумулятор 8300 мА·ч; зарядка 66 Вт; усиленная защита корпуса и влаги."),
        ("HONOR", "X8e", "AMOLED-дисплей; основная камера высокого разрешения; фронтальная камера для селфи; аккумулятор для повседневного использования; USB-C и NFC зависят от региональной версии. Проверьте точную комплектацию перед продажей."),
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
