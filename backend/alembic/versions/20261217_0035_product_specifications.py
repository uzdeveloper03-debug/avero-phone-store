"""Add editable technical specifications to phone products."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0035"
down_revision = "20261217_0034"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("products", sa.Column("specifications", sa.JSON(), nullable=True))
    op.execute(sa.text("UPDATE products SET specifications = '{}' WHERE specifications IS NULL"))


def downgrade():
    op.drop_column("products", "specifications")
