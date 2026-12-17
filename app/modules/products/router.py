from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Path
from pydantic import BaseModel, ConfigDict, Field, field_serializer
from sqlmodel import Session

from app.core.database import get_session
from app.modules.auth.dependencies import current_user, require_role
from app.modules.products.adapters.outbound.persistence import SqlProductRepository
from app.modules.products.application.services import (
    ProductCreationForbidden,
    create_product,
    get_product,
    list_products,
)
from app.modules.products.domain.entities import DuplicateProduct, InvalidProduct, Product
from app.modules.users.domain.entities import Role, User

router = APIRouter(prefix="/products", tags=["products"])


class ProductCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    name: str = Field(max_length=200)
    description: str | None = None
    price: Decimal = Field(gt=0, max_digits=18, decimal_places=2)
    stock: int = Field(strict=True, ge=0, le=2_147_483_647)


class ProductResponse(BaseModel):
    id: UUID
    name: str
    description: str | None
    price: Decimal
    stock: int

    @field_serializer("price")
    def serialize_price(self, value: Decimal) -> str:
        return format(value, ".2f")


@router.post("", status_code=201, response_model=ProductResponse)
def create(
    data: ProductCreate,
    actor: User = Depends(require_role(Role.ADMIN)),
    session: Session = Depends(get_session),
) -> Product:
    try:
        product = create_product(
            SqlProductRepository(session), actor, Product(**data.model_dump())
        )
    except DuplicateProduct as error:
        session.rollback()
        raise HTTPException(409, str(error)) from None
    except InvalidProduct as error:
        raise HTTPException(422, str(error)) from None
    except ProductCreationForbidden:
        raise HTTPException(403, "Insufficient permissions") from None
    session.commit()
    return product


@router.get("", response_model=list[ProductResponse], dependencies=[Depends(current_user)])
def catalog(session: Session = Depends(get_session)) -> list[Product]:
    return list_products(SqlProductRepository(session))


@router.get("/{id}", response_model=ProductResponse, dependencies=[Depends(current_user)])
def detail(
    product_id: UUID = Path(alias="id"),
    session: Session = Depends(get_session),
) -> Product:
    product = get_product(SqlProductRepository(session), product_id)
    if product is None:
        raise HTTPException(404, "Product not found")
    return product
