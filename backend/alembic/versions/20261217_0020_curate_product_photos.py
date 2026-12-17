"""Remove known editorial, screenshot and lineup images from phone galleries."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0020"
down_revision = "20261217_0019"
branch_labels = None
depends_on = None

# These patterns identify editorial assets, screenshots, social-preview graphics,
# or multi-device color lineups rather than an individual product photograph.
UNSUITABLE_URL_PARTS = (
    "/newsroom/",
    "/article/",
    "screenshot-",
    "faq-iphone-",
    "brightspotcdn.com",
    "opis-cdn.",
    "hardwarezone/",
    "gazeta.press/",
    "all_colors",
    "all-colors",
    "finish-lineup",
    "design_960lte",
    "iphone_17_pro_specs",
    "og.png",
)


def _is_unsuitable(url):
    lowered = (url or "").lower()
    return any(part in lowered for part in UNSUITABLE_URL_PARTS)


def upgrade():
    conn = op.get_bind()
    products = sa.table(
        "products",
        sa.column("id", sa.Integer),
        sa.column("image_url", sa.String),
        sa.column("gallery_images", sa.JSON),
    )
    rows = conn.execute(sa.select(
        products.c.id, products.c.image_url, products.c.gallery_images
    )).mappings().all()

    for row in rows:
        gallery = row["gallery_images"] or []
        if not isinstance(gallery, list):
            gallery = []
        original = list(dict.fromkeys(url for url in gallery if isinstance(url, str) and url.strip()))
        if not original and row["image_url"]:
            original = [row["image_url"]]

        cleaned = [url for url in original if not _is_unsuitable(url)]
        if not cleaned:
            # Never blank a product because every candidate needs manual review.
            continue

        # If the former lead image was editorial, keep one known product-photo
        # candidate rather than shifting unknown color-to-photo associations.
        if original and _is_unsuitable(original[0]):
            cleaned = cleaned[:1]

        if cleaned != original or row["image_url"] != cleaned[0]:
            conn.execute(products.update().where(
                products.c.id == row["id"]
            ).values(image_url=cleaned[0], gallery_images=cleaned))


def downgrade():
    # Removed editorial assets are intentionally not restored.
    pass
