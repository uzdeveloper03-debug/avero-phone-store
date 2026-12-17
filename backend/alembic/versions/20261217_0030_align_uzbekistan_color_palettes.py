"""Align a few color palettes with the exact Uzbekistan manufacturer pages."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0030"
down_revision = "20261217_0029"
branch_labels = None
depends_on = None

# These are the Uzbekistan-specific official palettes where they differ from
# the wider global palette used in 0029.
LOCAL_COLORS = {
    ("Samsung", "Galaxy A57 5G"): ["Awesome Navy", "Awesome Gray", "Awesome Violet"],
    ("Samsung", "Galaxy A37 5G"): ["Awesome Lavender", "Awesome Charcoal", "Awesome Graygreen"],
    ("HONOR", "X8d"): ["Light Blue", "Gray", "Black"],
    ("HONOR", "600"): ["Orange", "Black", "Golden White"],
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

    for (brand, model), colors in LOCAL_COLORS.items():
        product_id = conn.execute(
            sa.select(products.c.id).where(
                products.c.brand == brand,
                products.c.model == model,
            )
        ).scalar_one_or_none()
        if product_id is None:
            continue

        # Remove only obsolete palette variants that have no order or
        # installment history. Keep historical foreign-key targets intact.
        old_rows = conn.execute(
            sa.select(variants.c.id, variants.c.color).where(
                variants.c.product_id == product_id,
                variants.c.color.not_in(colors),
            )
        ).all()
        for variant_id, _color in old_rows:
            linked = conn.execute(sa.text("""
                SELECT EXISTS (SELECT 1 FROM orders WHERE variant_id = :vid)
                    OR EXISTS (SELECT 1 FROM installment_applications WHERE variant_id = :vid)
            """), {"vid": variant_id}).scalar_one()
            if not linked:
                conn.execute(variants.delete().where(variants.c.id == variant_id))

        existing = conn.execute(
            sa.select(
                variants.c.color,
                variants.c.storage_gb,
                variants.c.ram_gb,
                variants.c.price_uzs,
            ).where(variants.c.product_id == product_id)
        ).all()

        configurations = {}
        present = set()
        for color, storage, ram, price in existing:
            configurations.setdefault((storage, ram), price)
            present.add((color, storage, ram))

        additions = []
        for (storage, ram), price in configurations.items():
            for color in colors:
                if (color, storage, ram) not in present:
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
    pass
