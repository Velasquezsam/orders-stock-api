from decimal import Decimal
from unittest.mock import Mock
from uuid import uuid4

import pytest

from app.modules.orders.application import services
from app.modules.orders.domain import entities as domain
from app.modules.orders.domain.ports import OrderRepository
from app.modules.products.domain import entities as catalog
from app.modules.products.domain.ports import ProductRepository
from app.modules.users.domain.entities import Role, User


def setup_order():
    actor = User('buyer@example.com', '', Role.CUSTOMER)
    product = catalog.Product('Keyboard', Decimal('10.25'), 5)
    order = domain.Order(actor.id)
    order.add_item(product.id, 2, product.price)
    orders = Mock(spec=OrderRepository)
    products = Mock(spec=ProductRepository)
    orders.for_update.return_value = order
    return actor, product, order, orders, products


def test_confirm_order():
    actor, product, order, orders, products = setup_order()
    products.for_update.return_value = product
    result = services.confirm_order(orders, products, actor, order.id)
    assert result.status == domain.OrderStatus.CONFIRMED
    assert result.total == Decimal('20.50')
    orders.for_update.assert_called_once_with(order.id)
    products.for_update.assert_called_once_with(product.id)
    assert products.save_stock.call_args.args[0].stock == 3
    orders.save_status.assert_called_once_with(order)


@pytest.mark.parametrize('role', [Role.ADMIN, Role.CUSTOMER])
def test_confirm_foreign_or_admin(role):
    _, _, order, orders, products = setup_order()
    actor = User('other@example.com', '', role)
    with pytest.raises(services.OrderForbidden):
        services.confirm_order(orders, products, actor, order.id)
    products.for_update.assert_not_called()
    products.save_stock.assert_not_called()
    orders.save_status.assert_not_called()


def test_confirm_missing():
    actor, _, order, orders, products = setup_order()
    orders.for_update.return_value = None
    with pytest.raises(services.OrderNotFound):
        services.confirm_order(orders, products, actor, order.id)
    products.for_update.assert_not_called()


def test_all_stock_validated_before_writes():
    actor, product, order, orders, products = setup_order()
    second = catalog.Product('Monitor', Decimal('20.00'), 0)
    order.add_item(second.id, 1, second.price)
    products.for_update.side_effect = {product.id: product, second.id: second}.__getitem__
    with pytest.raises(catalog.InsufficientStock):
        services.confirm_order(orders, products, actor, order.id)
    products.save_stock.assert_not_called()
    orders.save_status.assert_not_called()
    assert order.status == domain.OrderStatus.PENDING


def test_products_locked_in_uuid_order():
    actor, product, order, orders, products = setup_order()
    second = catalog.Product('Monitor', Decimal('20.00'), 2)
    order.add_item(second.id, 1, second.price)
    products.for_update.side_effect = {product.id: product, second.id: second}.__getitem__
    services.confirm_order(orders, products, actor, order.id)
    assert [call.args[0] for call in products.for_update.call_args_list] == sorted([product.id, second.id])
