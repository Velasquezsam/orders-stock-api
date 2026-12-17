from decimal import Decimal
from uuid import UUID

from sqlalchemy import CheckConstraint, Column, Computed, String, UniqueConstraint, update
from sqlalchemy.dialects.postgresql import insert
from sqlmodel import Field, Session, SQLModel, select

from app.modules.products.domain.entities import Product


class ProductRow(SQLModel, table=True):
    __tablename__ = "products"
    __table_args__ = (
        CheckConstraint("price > 0", name="ck_products_price"),
        CheckConstraint("stock >= 0", name="ck_products_stock"),
        UniqueConstraint("name_key", name="uq_products_name_key"),
    )

    id: UUID = Field(primary_key=True)
    name: str
    name_key: str | None = Field(
        default=None, sa_column=Column(String, Computed("lower(btrim(name))", persisted=True), nullable=False)
    )
    description: str | None = None
    price: Decimal = Field(max_digits=18, decimal_places=2)
    stock: int


class SqlProductRepository:
    def __init__(self, session: Session):
        self.session = session

    def add(self, product: Product) -> bool:
        statement = (
            insert(ProductRow)
            .values(id=product.id, name=product.name, description=product.description,
                    price=product.price, stock=product.stock)
            .on_conflict_do_nothing(constraint="uq_products_name_key")
            .returning(ProductRow.id)
        )
        return self.session.execute(statement).scalar_one_or_none() is not None

    @staticmethod
    def _to_product(row: ProductRow) -> Product:
        return Product(**row.model_dump(exclude={"name_key"}))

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
