from dataclasses import dataclass, field
from datetime import UTC, datetime
from decimal import Decimal, localcontext
from enum import StrEnum
from uuid import UUID, uuid4


class OrderStatus(StrEnum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"


class OrderClosed(Exception):
    pass


class EmptyOrder(Exception):
    pass


class InvalidQuantity(ValueError):
    pass


def validate_quantity(quantity: int) -> None:
    if type(quantity) is not int or not 1 <= quantity <= 2_147_483_647:
        raise InvalidQuantity


@dataclass
class OrderItem:
    product_id: UUID
    quantity: int
    unit_price: Decimal
    id: UUID = field(default_factory=uuid4)

    def __post_init__(self) -> None:
        validate_quantity(self.quantity)

    def increase(self, quantity: int) -> None:
        validate_quantity(quantity)
        validate_quantity(self.quantity + quantity)
        self.quantity += quantity


@dataclass
class Order:
    customer_id: UUID
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    status: OrderStatus = OrderStatus.PENDING
    items: list[OrderItem] = field(default_factory=list)

    @property
    def total(self) -> Decimal:
        with localcontext() as context:
            context.prec = 38
            return sum(
                (item.unit_price * item.quantity for item in self.items),
                Decimal("0.00"),
            )

    def add_item(self, product_id: UUID, quantity: int, unit_price: Decimal) -> OrderItem:
        if self.status != OrderStatus.PENDING:
            raise OrderClosed
        for item in self.items:
            if item.product_id == product_id:
                item.increase(quantity)
                return item
        item = OrderItem(product_id, quantity, unit_price)
        self.items.append(item)
        self.items.sort(key=lambda line: line.id)
        return item

    def ensure_confirmable(self) -> None:
        if self.status != OrderStatus.PENDING:
            raise OrderClosed
        if not self.items:
            raise EmptyOrder

    def confirm(self) -> None:
        self.ensure_confirmable()
        self.status = OrderStatus.CONFIRMED
