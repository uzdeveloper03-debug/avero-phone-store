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


def downgrade():
    pass
