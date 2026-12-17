from decimal import Decimal
from uuid import uuid4

import pytest

from app.modules.orders.domain import entities as orders
from app.modules.products.domain import entities as products


def test_confirm_empty():
    order = orders.Order(uuid4())
    with pytest.raises(orders.EmptyOrder):
        order.confirm()
    assert order.status == orders.OrderStatus.PENDING


def test_confirm_once():
    order = orders.Order(uuid4())
    order.add_item(uuid4(), 2, Decimal('10.25'))
    order.confirm()
    assert order.status == orders.OrderStatus.CONFIRMED
    assert order.total == Decimal('20.50')
    with pytest.raises(orders.OrderClosed):
        order.confirm()


def test_product_stock_reduction():
    product = products.Product('Keyboard', Decimal('10.25'), 3)
    updated = product.deduct_stock(3)
    assert updated.stock == 0
    assert updated.id == product.id
    assert product.stock == 3


def test_insufficient_stock():
    product = products.Product('Keyboard', Decimal('10.25'), 1)
    with pytest.raises(products.InsufficientStock):
        product.deduct_stock(2)
    assert product.stock == 1


@pytest.mark.parametrize('quantity', [0, -1, True, 1.5])
def test_invalid_stock_deduction(quantity):
    product = products.Product('Keyboard', Decimal('10.25'), 5)
    with pytest.raises(products.InvalidProduct):
        product.deduct_stock(quantity)
