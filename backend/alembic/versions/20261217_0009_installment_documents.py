"""Store encrypted front/back passport images for installment applications."""
from alembic import op
import sqlalchemy as sa

revision = "20261217_0009"
down_revision = "20261217_0008"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "installment_documents",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("application_id", sa.Integer(), sa.ForeignKey("installment_applications.id", ondelete="CASCADE"), nullable=False),
        sa.Column("side", sa.String(length=8), nullable=False),
        sa.Column("mime_type", sa.String(length=32), nullable=False),
        sa.Column("nonce", sa.LargeBinary(length=12), nullable=False),
        sa.Column("ciphertext", sa.LargeBinary(), nullable=False),
        sa.Column("uploaded_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("application_id", "side", name="uq_installment_document_side"),
    )
    op.create_index("ix_installment_documents_application_id", "installment_documents", ["application_id"])


def downgrade():
    op.drop_index("ix_installment_documents_application_id", table_name="installment_documents")
    op.drop_table("installment_documents")
