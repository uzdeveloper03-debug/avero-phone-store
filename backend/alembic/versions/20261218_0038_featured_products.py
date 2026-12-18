"""Add curated featured product placement."""
from alembic import op
import sqlalchemy as sa
revision = "20261218_0038"
down_revision = "20261218_0037"
branch_labels = None
depends_on = None
def upgrade() -> None:
    op.add_column("products", sa.Column("is_featured", sa.Boolean(), nullable=False, server_default=sa.false()))
def downgrade() -> None:
    op.drop_column("products", "is_featured")
