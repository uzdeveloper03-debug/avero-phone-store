"""Clear existing customer orders and their TolovGo payment records once."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0012"
down_revision = "20261217_0011"
branch_labels = None
depends_on = None


def upgrade():
    # Payments reference orders, so remove payment rows first.
    op.execute(sa.text("DELETE FROM payments"))
    op.execute(sa.text("DELETE FROM orders"))


def downgrade():
    # Deleted orders and payment history cannot be reconstructed.
    pass
