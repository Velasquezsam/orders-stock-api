from typing import Protocol
from uuid import UUID

from app.modules.products.domain.entities import Product


class ProductRepository(Protocol):
    def add(self, product: Product) -> None: ...

    def list_all(self) -> list[Product]: ...

    def by_id(self, product_id: UUID) -> Product | None: ...
