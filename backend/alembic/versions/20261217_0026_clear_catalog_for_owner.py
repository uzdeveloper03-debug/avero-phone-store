"""Clear the existing catalog so the owner can rebuild it from the admin panel."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0026"
down_revision = "20261217_0025"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    # Refuse to erase historical purchases or installment applications if any were
    # recreated after the earlier cleanup. Product variants are referenced by both.
    orders = bind.execute(sa.text("SELECT count(*) FROM orders")).scalar_one()
    applications = bind.execute(sa.text("SELECT count(*) FROM installment_applications")).scalar_one()
    if orders or applications:
        raise RuntimeError(
            "Catalog reset stopped: orders or installment applications still reference product variants. "
            "Export/clear those records explicitly before resetting the catalog."
        )
    bind.execute(sa.text("DELETE FROM product_photos"))
    bind.execute(sa.text("DELETE FROM products"))
    # Product variants are removed by products.product_id ON DELETE CASCADE.


def downgrade():
    # Deleted catalog content cannot be reconstructed.
    pass
