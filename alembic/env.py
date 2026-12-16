from alembic import context
from sqlmodel import SQLModel

from app.core.database import engine
from app.modules.orders.adapters.outbound.persistence import OrderItemRow, OrderRow  # noqa: F401
from app.modules.products.adapters.outbound.persistence import ProductRow  # noqa: F401
from app.modules.users.adapters.outbound.persistence import UserRow  # noqa: F401


def run_migrations() -> None:
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=SQLModel.metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    context.configure(
        url=engine.url, target_metadata=SQLModel.metadata, literal_binds=True
    )
    with context.begin_transaction():
        context.run_migrations()
else:
    run_migrations()
