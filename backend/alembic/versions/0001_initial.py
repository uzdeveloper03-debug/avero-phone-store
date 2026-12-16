"""Initial AVERO schema."""
from alembic import op
import sqlalchemy as sa
revision="0001_initial"
down_revision=None
branch_labels=None
depends_on=None
def upgrade():
 op.create_table("products",sa.Column("id",sa.Integer,primary_key=True),sa.Column("brand",sa.String(80),nullable=False),sa.Column("model",sa.String(120),nullable=False),sa.Column("description",sa.Text,nullable=False),sa.Column("condition",sa.String(16),nullable=False),sa.Column("image_url",sa.String(500)),sa.Column("is_active",sa.Boolean,nullable=False))
 op.create_index("ix_products_brand","products",["brand"]);op.create_index("ix_products_model","products",["model"])
 op.create_table("product_variants",sa.Column("id",sa.Integer,primary_key=True),sa.Column("product_id",sa.Integer,sa.ForeignKey("products.id",ondelete="CASCADE"),nullable=False),sa.Column("color",sa.String(50),nullable=False),sa.Column("storage_gb",sa.Integer,nullable=False),sa.Column("ram_gb",sa.Integer,nullable=False),sa.Column("price_uzs",sa.Numeric(14,2),nullable=False));op.create_index("ix_product_variants_product_id","product_variants",["product_id"])
 op.create_table("customers",sa.Column("id",sa.Integer,primary_key=True),sa.Column("name",sa.String(120),nullable=False),sa.Column("phone",sa.String(32),nullable=False),sa.Column("address",sa.Text,nullable=False));op.create_index("ix_customers_phone","customers",["phone"])
 op.create_table("orders",sa.Column("id",sa.Integer,primary_key=True),sa.Column("customer_id",sa.Integer,sa.ForeignKey("customers.id"),nullable=False),sa.Column("variant_id",sa.Integer,sa.ForeignKey("product_variants.id"),nullable=False),sa.Column("amount_uzs",sa.Numeric(14,2),nullable=False),sa.Column("status",sa.String(32),nullable=False),sa.Column("payment_status",sa.String(24),nullable=False))
 op.create_table("installment_applications",sa.Column("id",sa.Integer,primary_key=True),sa.Column("customer_id",sa.Integer,sa.ForeignKey("customers.id"),nullable=False),sa.Column("variant_id",sa.Integer,sa.ForeignKey("product_variants.id"),nullable=False),sa.Column("term_months",sa.Integer,nullable=False),sa.Column("down_payment_uzs",sa.Numeric(14,2)),sa.Column("status",sa.String(24),nullable=False),sa.Column("admin_note",sa.Text,nullable=False))
def downgrade():
 op.drop_table("installment_applications");op.drop_table("orders");op.drop_index("ix_customers_phone",table_name="customers");op.drop_table("customers");op.drop_index("ix_product_variants_product_id",table_name="product_variants");op.drop_table("product_variants");op.drop_index("ix_products_model",table_name="products");op.drop_index("ix_products_brand",table_name="products");op.drop_table("products")
