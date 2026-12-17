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


def downgrade():
    pass
