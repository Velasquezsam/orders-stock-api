from decimal import Decimal
from uuid import uuid4

import pytest

from app.modules.orders.domain.entities import Order, OrderItem


@pytest.mark.parametrize("quantity", [0, -1, True, 1.5])
def test_invalid_item_quantity(quantity):
    with pytest.raises(ValueError):
        OrderItem(uuid4(), quantity, Decimal("1.00"))


def test_order_total():
    order = Order(uuid4())
    first = uuid4()
    order.add_item(first, 1, Decimal("10.25"))
    order.add_item(uuid4(), 3, Decimal("0.10"))
    order.add_item(first, 1, Decimal("15.99"))
    assert isinstance(order.total, Decimal)
    assert order.total == Decimal("20.80"), order.total


def test_total_large_values():
    order = Order(uuid4())
    for _ in range(6):
        order.add_item(uuid4(), 2_000_000_000, Decimal("9999999999999999.99"))
    order.add_item(uuid4(), 1, Decimal("0.01"))
    assert order.total == Decimal("119999999999999999880000000.01"), order.total
