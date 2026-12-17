from uuid import UUID

from app.modules.auth.application.services import has_role
from app.modules.products.domain.entities import DuplicateProduct, Product
from app.modules.products.domain.ports import ProductRepository
from app.modules.users.domain.entities import Role, User


class ProductCreationForbidden(PermissionError):
    pass


def create_product(products: ProductRepository, actor: User, product: Product) -> Product:
    if not has_role(actor, Role.ADMIN):
        raise ProductCreationForbidden
    if not products.add(product):
        raise DuplicateProduct("A product with this name already exists")
    return product


def list_products(products: ProductRepository) -> list[Product]:
    return products.list_all()


def get_product(products: ProductRepository, product_id: UUID) -> Product | None:
    return products.by_id(product_id)
