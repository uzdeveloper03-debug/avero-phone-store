"""Link customer records to verified Telegram accounts.

Revision ID: 20261217_0002
Revises: 0001_initial
"""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0002"
down_revision = "0002_tolovgo_payments"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("customers", sa.Column("telegram_id", sa.Integer(), nullable=True))
    op.create_index("ix_customers_telegram_id", "customers", ["telegram_id"], unique=True)


def downgrade():
    op.drop_index("ix_customers_telegram_id", table_name="customers")
    op.drop_column("customers", "telegram_id")
