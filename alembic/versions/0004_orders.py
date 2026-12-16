"""Crear pedidos y elementos sin modificar el inventario."""

import sqlalchemy as sa
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "orders",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("customer_id", sa.Uuid(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("total", sa.Numeric(38, 2), nullable=False),
        sa.CheckConstraint("status IN ('PENDING', 'CONFIRMED')", name="ck_orders_status"),
        sa.CheckConstraint("total >= 0", name="ck_orders_total"),
    )
    op.create_index("ix_orders_customer_id", "orders", ["customer_id"])
    op.create_table(
        "order_items",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("order_id", sa.Uuid(), sa.ForeignKey("orders.id"), nullable=False),
        sa.Column("product_id", sa.Uuid(), sa.ForeignKey("products.id"), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("unit_price", sa.Numeric(18, 2), nullable=False),
        sa.UniqueConstraint("order_id", "product_id", name="uq_order_product"),
        sa.CheckConstraint("quantity > 0", name="ck_items_quantity"),
        sa.CheckConstraint("unit_price > 0", name="ck_items_price"),
    )


def downgrade() -> None:
    op.drop_table("order_items")
    op.drop_table("orders")
