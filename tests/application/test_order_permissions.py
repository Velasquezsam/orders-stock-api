from unittest.mock import Mock
from uuid import uuid4

import pytest

from app.modules.orders.application.services import (
    OrderForbidden,
    add_item,
    create_order,
    get_order,
)
from app.modules.orders.domain.entities import Order
from app.modules.orders.domain.ports import OrderRepository
from app.modules.products.domain.ports import ProductRepository
from app.modules.users.domain.entities import Role, User


def test_admin_cannot_create_or_edit_orders():
    admin = User("admin@example.com", "", Role.ADMIN)
    orders = Mock(spec=OrderRepository)
    products = Mock(spec=ProductRepository)
    with pytest.raises(OrderForbidden):
        create_order(orders, admin)
    with pytest.raises(OrderForbidden):
        add_item(orders, products, admin, uuid4(), uuid4(), 1)
    orders.add.assert_not_called()
    orders.save_item.assert_not_called()


def test_foreign_order_denied_before_product_lookup():
    actor = User("buyer@example.com", "", Role.CUSTOMER)
    order = Order(uuid4())
    orders = Mock(spec=OrderRepository)
    orders.by_id.return_value = orders.for_update.return_value = order
    products = Mock(spec=ProductRepository)
    with pytest.raises(OrderForbidden):
        get_order(orders, actor, order.id)
    with pytest.raises(OrderForbidden):
        add_item(orders, products, actor, order.id, uuid4(), 1)
    products.by_id.assert_not_called()
    orders.save_item.assert_not_called()
