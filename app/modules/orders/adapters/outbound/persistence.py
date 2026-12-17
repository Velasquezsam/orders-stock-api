from datetime import datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import CheckConstraint, DateTime, UniqueConstraint, update
from sqlalchemy.dialects.postgresql import insert
from sqlmodel import Field, SQLModel, Session, select

from app.modules.orders.domain.entities import Order, OrderItem, OrderStatus


class OrderRow(SQLModel, table=True):
    __tablename__ = "orders"
    __table_args__ = (
        CheckConstraint("status IN ('PENDING', 'CONFIRMED')", name="ck_orders_status"),
        CheckConstraint("total >= 0", name="ck_orders_total"),
    )

    id: UUID = Field(primary_key=True)
    customer_id: UUID = Field(foreign_key="users.id", index=True)
    created_at: datetime = Field(sa_type=DateTime(timezone=True))
    status: str
    total: Decimal = Field(max_digits=38, decimal_places=2)


class OrderItemRow(SQLModel, table=True):
    __tablename__ = "order_items"
    __table_args__ = (
        UniqueConstraint("order_id", "product_id", name="uq_order_product"),
        CheckConstraint("quantity > 0", name="ck_items_quantity"),
        CheckConstraint("unit_price > 0", name="ck_items_price"),
    )

    id: UUID = Field(primary_key=True)
    order_id: UUID = Field(foreign_key="orders.id")
    product_id: UUID = Field(foreign_key="products.id")
    quantity: int
    unit_price: Decimal = Field(max_digits=18, decimal_places=2)


class SqlOrderRepository:
    def __init__(self, session: Session):
        self.session = session

    def add(self, order: Order) -> None:
        self.session.add(OrderRow.model_validate(order, from_attributes=True))

    def _read(self, statement) -> list[Order]:
        statement = (
            statement.outerjoin(OrderItemRow, OrderItemRow.order_id == OrderRow.id)
            .order_by(OrderRow.created_at, OrderRow.id, OrderItemRow.id)
        )
        orders: dict[UUID, Order] = {}
        for row, item in self.session.exec(statement):
            if row.id not in orders:
                orders[row.id] = Order(
                    id=row.id,
                    customer_id=row.customer_id,
                    created_at=row.created_at,
                    status=OrderStatus(row.status),
                )
            if item is not None:
                orders[row.id].items.append(
                    OrderItem(**item.model_dump(exclude={"order_id"}))
                )
        return list(orders.values())

    def by_id(self, order_id: UUID) -> Order | None:
        query = select(OrderRow, OrderItemRow).where(OrderRow.id == order_id)
        orders = self._read(query)
        return orders[0] if orders else None

    def list_orders(self, customer_id: UUID | None) -> list[Order]:
        query = select(OrderRow, OrderItemRow)
        if customer_id is not None:
            query = query.where(OrderRow.customer_id == customer_id)
        return self._read(query)

    def for_update(self, order_id: UUID) -> Order | None:
        # Leer los elementos después de adquirir el bloqueo del pedido.
        lock = select(OrderRow.id).where(OrderRow.id == order_id).with_for_update()
        if self.session.exec(lock).one_or_none() is None:
            return None
        return self.by_id(order_id)

    def save_item(self, order: Order, item: OrderItem) -> None:
        statement = insert(OrderItemRow).values(
            id=item.id,
            order_id=order.id,
            product_id=item.product_id,
            quantity=item.quantity,
            unit_price=item.unit_price,
        )
        self.session.execute(
            statement.on_conflict_do_update(
                constraint="uq_order_product", set_={"quantity": item.quantity}
            )
        )
        self.session.execute(
            update(OrderRow).where(OrderRow.id == order.id).values(total=order.total)
        )

    def save_status(self, order: Order) -> None:
        self.session.execute(
            update(OrderRow)
            .where(OrderRow.id == order.id)
            .values(status=order.status.value, total=order.total)
        )
