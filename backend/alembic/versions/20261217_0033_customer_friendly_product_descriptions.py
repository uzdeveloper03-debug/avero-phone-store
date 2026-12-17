"""Shorten used-phone copy and remove internal photo-workflow wording from catalog descriptions."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0033"
down_revision = "20261217_0032"
branch_labels = None
depends_on = None


def upgrade():
    conn = op.get_bind()
    products = sa.table(
        "products",
        sa.column("id", sa.Integer),
        sa.column("condition", sa.String(16)),
        sa.column("description", sa.Text),
    )
    rows = conn.execute(
        sa.select(products.c.id, products.c.condition, products.c.description)
    ).all()

    for row in rows:
        description = row.description or ""
        if row.condition == "used":
            updated = (
                "Б/у смартфон в хорошем состоянии.\n"
                "Экран без трещин, основные функции исправны. "
                "Состояние аккумулятора и историю ремонта уточняйте перед покупкой."
            )
        else:
            updated = description.replace(" Фото добавляется магазином.", "")
            updated = updated.replace("Фото добавляется магазином.", "")
            updated = updated.strip()
        if updated != description:
            conn.execute(
                products.update()
                .where(products.c.id == row.id)
                .values(description=updated)
            )


def downgrade():
    # Customer-facing wording intentionally remains concise on downgrade.
    pass
