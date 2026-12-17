"""Keep only the front passport image for installment applications."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0011"
down_revision = "20261217_0010"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(sa.text("DELETE FROM installment_documents WHERE side <> 'front'"))


def downgrade():
    # Deleted back-side images cannot be restored.
    pass
