"""Align added phone variants with current Uzbekistan configurations and pricing."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0023"
down_revision = "20261217_0022"
branch_labels = None
depends_on = None


PRICE_UPDATES = {
    ("Samsung", "Galaxy A57 5G", 128, 8): 4790000,
    ("Samsung", "Galaxy A57 5G", 256, 8): 5690000,
    ("Samsung", "Galaxy A37 5G", 128, 8): 4390000,
    ("Samsung", "Galaxy A37 5G", 256, 8): 4890000,
    ("Samsung", "Galaxy A27 5G", 128, 6): 3390000,
    ("Samsung", "Galaxy A27 5G", 256, 8): 3990000,
    ("Xiaomi", "Redmi Note 17 Pro Max 5G", 256, 8): 5590000,
    ("Xiaomi", "Redmi Note 17 Pro Max 5G", 512, 8): 5790000,
    ("HONOR", "X9e Pro", 256, 6): 5290000,
    ("HONOR", "X9e Pro", 256, 8): 6090000,
}


def upgrade():
    bind = op.get_bind()
    products = sa.table(
        "products",
        sa.column("id", sa.Integer),
        sa.column("brand", sa.String(80)),
        sa.column("model", sa.String(120)),
    )
    variants = sa.table(
        "product_variants",
        sa.column("product_id", sa.Integer),
        sa.column("color", sa.String(50)),
        sa.column("storage_gb", sa.Integer),
        sa.column("ram_gb", sa.Integer),
        sa.column("price_uzs", sa.Numeric(14, 2)),
    )

    # Galaxy A37 is sold locally in 8/128 GB, not the 6/128 GB placeholder.
    a37_id = bind.execute(
        sa.select(products.c.id).where(
            products.c.brand == "Samsung", products.c.model == "Galaxy A37 5G"
        )
    ).scalar_one_or_none()
    if a37_id is not None:
        bind.execute(
            variants.update()
            .where(
                variants.c.product_id == a37_id,
                variants.c.storage_gb == 128,
                variants.c.ram_gb == 6,
            )
            .values(ram_gb=8)
        )

    # The regional X9e Pro catalog lists three finishes; remove the non-local purple option.
    x9e_id = bind.execute(
        sa.select(products.c.id).where(
            products.c.brand == "HONOR", products.c.model == "X9e Pro"
        )
    ).scalar_one_or_none()
    if x9e_id is not None:
        bind.execute(
            variants.delete().where(
                variants.c.product_id == x9e_id,
                variants.c.color == "Deep Purple",
            )
        )

    for (brand, model, storage_gb, ram_gb), price in PRICE_UPDATES.items():
        product_id = bind.execute(
            sa.select(products.c.id).where(
                products.c.brand == brand, products.c.model == model
            )
        ).scalar_one_or_none()
        if product_id is None:
            continue
        bind.execute(
            variants.update()
            .where(
                variants.c.product_id == product_id,
                variants.c.storage_gb == storage_gb,
                variants.c.ram_gb == ram_gb,
            )
            .values(price_uzs=price)
        )


def downgrade():
    # Price and configuration corrections are intentionally retained.
    pass
