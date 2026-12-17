from decimal import Decimal
from unittest.mock import Mock

import pytest

from app.modules.products.application.services import ProductCreationForbidden, create_product
from app.modules.products.domain.entities import DuplicateProduct, Product
from app.modules.products.domain.ports import ProductRepository
from app.modules.users.domain.entities import Role, User


def test_create_product_checks_role_without_http():
    repository = Mock(spec=ProductRepository)
    repository.add.return_value = True
    product = Product("Mouse", Decimal("2.00"), 3)
    customer = User("buyer@example.com", "", Role.CUSTOMER)
    with pytest.raises(ProductCreationForbidden):
        create_product(repository, customer, product)
    repository.add.assert_not_called()
    admin = User("admin@example.com", "", Role.ADMIN)
    assert create_product(repository, admin, product) == product
    repository.add.assert_called_once_with(product)


def test_duplicate_product_rejected_by_use_case():
    repository = Mock(spec=ProductRepository)
    repository.add.return_value = False
    admin = User("admin@example.com", "", Role.ADMIN)
    product = Product("Mouse", Decimal("2.00"), 3)
    with pytest.raises(DuplicateProduct, match="already exists"):
        create_product(repository, admin, product)
