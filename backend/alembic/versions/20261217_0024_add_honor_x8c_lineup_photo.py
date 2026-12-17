"""Add the missing HONOR X8c four-color lineup photo."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0024"
down_revision = "20261217_0023"
branch_labels = None
depends_on = None


def upgrade():
    products = sa.table(
        "products",
        sa.column("brand", sa.String(80)),
        sa.column("model", sa.String(120)),
        sa.column("image_url", sa.String(500)),
        sa.column("gallery_images", sa.JSON),
    )
    # One square, white-background lineup image showing all four official finishes.
    lineup_url = "https://storage.micromagma.ma/micromagma/bc6b3157-0517-44e6-a40b-c158977a500e.png"
    op.get_bind().execute(
        products.update()
        .where(products.c.brand == "HONOR", products.c.model == "X8c")
        .values(image_url=lineup_url, gallery_images=[lineup_url])
    )


def downgrade():
    # Keep the working product image in place.
    pass
