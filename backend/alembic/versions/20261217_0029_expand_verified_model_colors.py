"""Expand every catalog configuration into the manufacturer's marketed color options.

Color names are based on manufacturer product pages/specifications checked 2026-12-17.
Region-specific availability can differ; this is the model's published color palette.
"""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0029"
down_revision = "20261217_0028"
branch_labels = None
depends_on = None

# Product model -> marketed finish names (English labels are also used by the UI swatches).
COLORS = {
    ("Apple", "iPhone 18 Pro Max"): ["Black", "Silver", "Glacier", "Burgundy"],
    ("Apple", "iPhone 18 Pro"): ["Black", "Silver", "Glacier", "Burgundy"],
    ("Apple", "iPhone 17 Pro Max"): ["Silver", "Cosmic Orange", "Deep Blue"],
    ("Apple", "iPhone 17 Pro"): ["Silver", "Cosmic Orange", "Deep Blue"],
    ("Apple", "iPhone 17"): ["Black", "White", "Mist Blue", "Sage", "Lavender"],
    ("Apple", "iPhone 16 Pro Max"): ["Black Titanium", "White Titanium", "Natural Titanium", "Desert Titanium"],
    ("Apple", "iPhone 16"): ["Black", "White", "Pink", "Teal", "Ultramarine"],
    ("Apple", "iPhone 15"): ["Black", "Blue", "Green", "Yellow", "Pink"],

    ("Samsung", "Galaxy S26 Ultra"): ["Violet", "Black", "White"],
    ("Samsung", "Galaxy S26"): ["Violet", "Black", "White"],
    ("Samsung", "Galaxy A57 5G"): ["Awesome Navy", "Awesome Icyblue", "Awesome Gray", "Awesome Violet"],
    ("Samsung", "Galaxy A37 5G"): ["Awesome Lavender", "Awesome Charcoal", "Awesome Graygreen", "White"],
    ("Samsung", "Galaxy A27 5G"): ["Black", "Dark Blue", "Light Pink"],
    ("Samsung", "Galaxy A18"): ["Black", "Silver", "Light Blue"],
    ("Samsung", "Galaxy A17"): ["Black", "Gray", "Light Blue"],
    ("Samsung", "Galaxy A08"): ["Black", "Silver", "Light Green"],

    ("Xiaomi", "Redmi Note 17 Pro Max 5G"): ["Black", "Green", "Purple", "Cloud Blush"],
    ("Xiaomi", "Redmi Note 17 Pro 5G"): ["Sky Blue", "Satin Orange", "Purple", "Black"],
    ("Xiaomi", "Redmi Note 17"): ["Black", "Purple", "Blue"],
    ("Xiaomi", "Redmi 17"): ["Black", "Deep Blue", "Lotus Purple", "Oak Green"],
    ("Xiaomi", "Xiaomi 17T Pro"): ["Black", "Deep Violet", "Deep Blue"],
    ("Xiaomi", "Xiaomi 17T"): ["Black", "Purple", "Blue", "White"],

    ("HONOR", "X9d"): ["Burgundy", "Dawn Gold", "Midnight Black"],
    ("HONOR", "X9e Pro"): ["Dawn Orange", "Midnight Black", "Glacier White"],
    ("HONOR", "X8d"): ["Desert Gold", "Meteor Silver", "Velvet Black"],
    ("HONOR", "X8e"): ["Dawn Orange", "Desert Gold", "Velvet Black"],
    ("HONOR", "600 Pro"): ["Golden White", "Orange", "Black"],
    ("HONOR", "600"): ["Golden White", "Velvet Gray", "Velvet Black"],
}


def upgrade():
    conn = op.get_bind()
    products = sa.table(
        "products",
        sa.column("id", sa.Integer),
        sa.column("brand", sa.String(80)),
        sa.column("model", sa.String(120)),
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

    for (brand, model), colors in COLORS.items():
        product_id = conn.execute(
            sa.select(products.c.id).where(
                products.c.brand == brand,
                products.c.model == model,
            )
        ).scalar_one_or_none()
        if product_id is None:
            continue

        existing = conn.execute(
            sa.select(
                variants.c.color,
                variants.c.storage_gb,
                variants.c.ram_gb,
                variants.c.price_uzs,
            ).where(variants.c.product_id == product_id)
        ).all()

        # Existing Black rows are the price/configuration source. Add one row
        # per other color and exact memory configuration, retaining its price.
        configurations = {}
        for color, storage, ram, price in existing:
            configurations[(storage, ram)] = price

        present = {
            (color, storage, ram)
            for color, storage, ram, _price in existing
        }
        additions = []
        for storage_ram, price in configurations.items():
            storage, ram = storage_ram
            for color in colors:
                key = (color, storage, ram)
                if key not in present:
                    additions.append({
                        "product_id": product_id,
                        "color": color,
                        "storage_gb": storage,
                        "ram_gb": ram,
                        "price_uzs": price,
                    })
        if additions:
            conn.execute(variants.insert(), additions)


def downgrade():
    # Keep catalog variants on downgrade to avoid deleting variants that may
    # already have been selected by customers or referenced by order history.
    pass
