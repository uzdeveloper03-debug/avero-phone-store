"""Clear installment applications and encrypted passport documents."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0013"
down_revision = "20261217_0012"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(sa.text("DELETE FROM installment_documents"))
    op.execute(sa.text("DELETE FROM installment_applications"))


def downgrade():
    # Deleted applications and passport documents cannot be restored.
    pass
