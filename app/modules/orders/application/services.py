from uuid import UUID

from app.modules.orders.domain.entities import Order
from app.modules.orders.domain.ports import OrderRepository
from app.modules.products.domain.ports import ProductRepository
from app.modules.users.domain.entities import Role, User


class OrderForbidden(Exception):
    pass


class OrderNotFound(Exception):
    pass


class ProductNotFound(Exception):
    pass


def _accessible(order: Order | None, actor: User) -> Order:
    if order is None:
        raise OrderNotFound
    if actor.role != Role.ADMIN and actor.id != order.customer_id:
        raise OrderForbidden
    return order


def create_order(orders: OrderRepository, actor: User) -> Order:
    if actor.role != Role.CUSTOMER:
        raise OrderForbidden
    order = Order(customer_id=actor.id)
    orders.add(order)
    return order


def get_order(orders: OrderRepository, actor: User, order_id: UUID) -> Order:
    return _accessible(orders.by_id(order_id), actor)


def list_orders(orders: OrderRepository, actor: User) -> list[Order]:
    customer_id = None if actor.role == Role.ADMIN else actor.id
    return orders.list_orders(customer_id)


def add_item(
    orders: OrderRepository,
    products: ProductRepository,
    actor: User,
    order_id: UUID,
    product_id: UUID,
    quantity: int,
) -> Order:
    if actor.role != Role.CUSTOMER:
        raise OrderForbidden
    order = _accessible(orders.for_update(order_id), actor)
    product = products.by_id(product_id)
    if product is None:
        raise ProductNotFound
    item = order.add_item(product.id, quantity, product.price)
    orders.save_item(order, item)
    return order


def confirm_order(
    orders: OrderRepository,
    products: ProductRepository,
    actor: User,
    order_id: UUID,
) -> Order:
    if actor.role != Role.CUSTOMER:
        raise OrderForbidden
    order = _accessible(orders.for_update(order_id), actor)
    order.ensure_confirmable()

    # Lock products in a stable order and validate all stock before any write.
    updated_products = []
    for item in sorted(order.items, key=lambda line: line.product_id):
        product = products.for_update(item.product_id)
        if product is None:
            raise ProductNotFound
        updated_products.append(product.deduct_stock(item.quantity))

    for product in updated_products:
        products.save_stock(product)
    order.confirm()
    orders.save_status(order)
    return order
