from decimal import Decimal
from uuid import UUID

from sqlalchemy import CheckConstraint, update
from sqlmodel import Field, Session, SQLModel, select

from app.modules.products.domain.entities import Product


class ProductRow(SQLModel, table=True):
    __tablename__ = "products"
    __table_args__ = (
        CheckConstraint("price > 0", name="ck_products_price"),
        CheckConstraint("stock >= 0", name="ck_products_stock"),
    )

    id: UUID = Field(primary_key=True)
    name: str
    description: str | None = None
    price: Decimal = Field(max_digits=18, decimal_places=2)
    stock: int


class SqlProductRepository:
    def __init__(self, session: Session):
        self.session = session

    def add(self, product: Product) -> None:
        self.session.add(ProductRow.model_validate(product, from_attributes=True))

    @staticmethod
    def _to_product(row: ProductRow) -> Product:
        return Product(**row.model_dump())

    def list_all(self) -> list[Product]:
        rows = self.session.exec(select(ProductRow).order_by(ProductRow.id))
        return [self._to_product(row) for row in rows]

    def by_id(self, product_id: UUID) -> Product | None:
        row = self.session.get(ProductRow, product_id)
        return self._to_product(row) if row is not None else None

    def for_update(self, product_id: UUID) -> Product | None:
        statement = (
            select(ProductRow)
            .where(ProductRow.id == product_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        row = self.session.exec(statement).one_or_none()
        return self._to_product(row) if row is not None else None

    def save_stock(self, product: Product) -> None:
        self.session.execute(
            update(ProductRow)
            .where(ProductRow.id == product.id)
            .values(stock=product.stock)
        )
