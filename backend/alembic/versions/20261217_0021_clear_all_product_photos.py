"""Clear every existing product photo while preserving products and variants."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0021"
down_revision = "20261217_0020"
branch_labels = None
depends_on = None


def upgrade():
    products = sa.table(
        "products",
        sa.column("image_url", sa.String(500)),
        sa.column("gallery_images", sa.JSON),
    )
    op.get_bind().execute(
        products.update().values(image_url=None, gallery_images=[])
    )


def downgrade():
    # Photo URLs are intentionally not restored; they will be added again later.
    pass
