from decimal import Decimal

import pytest

from app.modules.products.domain.entities import InvalidProduct, Product


@pytest.mark.parametrize("price", ["0", "-1", "1.111", "NaN", "Infinity"])
def test_invalid_price(price):
    with pytest.raises(InvalidProduct):
        Product("Mouse", Decimal(price), 1)


@pytest.mark.parametrize("stock", [-1, True, 1.2])
def test_invalid_stock(stock):
    with pytest.raises(InvalidProduct):
        Product("Mouse", Decimal("1"), stock)


def test_blank_name():
    with pytest.raises(InvalidProduct):
        Product("   ", Decimal("1"), 0)
