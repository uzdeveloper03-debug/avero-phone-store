"""Add TolovGo payment tracking."""
from alembic import op
import sqlalchemy as sa

revision = "0002_tolovgo_payments"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "payments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("order_id", sa.Integer(), sa.ForeignKey("orders.id"), nullable=False),
        sa.Column("provider", sa.String(32), nullable=False, server_default="tolovgo"),
        sa.Column("provider_order_id", sa.String(80), nullable=False),
        sa.Column("amount_uzs", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(24), nullable=False, server_default="pending"),
        sa.Column("pay_url", sa.String(1000), nullable=False),
    )
    op.create_index("ix_payments_order_id", "payments", ["order_id"])
    op.create_index("ix_payments_provider_order_id", "payments", ["provider_order_id"], unique=True)


def downgrade():
    op.drop_index("ix_payments_provider_order_id", table_name="payments")
    op.drop_index("ix_payments_order_id", table_name="payments")
    op.drop_table("payments")
