"""Impedir duplicados por nombre normalizado, sin eliminar datos existentes."""

import sqlalchemy as sa
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Si existen duplicados, PostgreSQL rechaza la restricción y revierte
    # la migración completa. No fusionar UUID ni inventario automáticamente.
    op.add_column(
        "products",
        sa.Column("name_key", sa.String(), sa.Computed("lower(btrim(name))", persisted=True), nullable=False),
    )
    op.create_unique_constraint("uq_products_name_key", "products", ["name_key"])


def downgrade() -> None:
    op.drop_constraint("uq_products_name_key", "products", type_="unique")
    op.drop_column("products", "name_key")
