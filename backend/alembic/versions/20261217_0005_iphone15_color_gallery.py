"""Reserve the next catalogue revision for final data normalization."""
from alembic import op

revision = "20261217_0005"
down_revision = "20261217_0004"
branch_labels = None
depends_on = None


def upgrade():
    # All catalogue normalization is applied idempotently in revision 0006.
    pass


def downgrade():
    pass
