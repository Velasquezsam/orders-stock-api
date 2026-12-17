from dataclasses import dataclass, field, replace
from decimal import Decimal
from uuid import UUID, uuid4


class InvalidProduct(ValueError):
    pass


class DuplicateProduct(ValueError):
    pass


class InsufficientStock(Exception):
    pass


@dataclass(frozen=True)
class Product:
    name: str
    price: Decimal
    stock: int
    description: str | None = None
    id: UUID = field(default_factory=uuid4)

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise InvalidProduct("Name is required")
        if len(self.name.strip()) > 200:
            raise InvalidProduct("Name must have at most 200 characters")
        object.__setattr__(self, "name", self.name.strip())
        if type(self.stock) is not int or self.stock < 0:
            raise InvalidProduct("Stock must be a non-negative integer")
        if (
            not isinstance(self.price, Decimal)
            or not self.price.is_finite()
            or self.price <= 0
            or self.price.as_tuple().exponent < -2
        ):
            raise InvalidProduct("Price must be positive with at most two decimals")

    def deduct_stock(self, quantity: int) -> "Product":
        if type(quantity) is not int or quantity <= 0:
            raise InvalidProduct("Quantity must be a positive integer")
        if quantity > self.stock:
            raise InsufficientStock
        return replace(self, stock=self.stock - quantity)
