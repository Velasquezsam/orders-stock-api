from datetime import datetime
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Path
from pydantic import BaseModel, ConfigDict, Field
from sqlmodel import Session

from app.core.database import get_session
from app.core.http_errors import error_responses
from app.modules.auth.dependencies import current_user, require_role
from app.modules.orders.adapters.outbound.persistence import SqlOrderRepository
from app.modules.orders.application.services import (
    OrderForbidden,
    OrderNotFound,
    ProductNotFound,
    add_item,
    confirm_order,
    create_order,
    get_order,
    list_orders,
)
from app.modules.orders.domain.entities import (
    EmptyOrder,
    InvalidQuantity,
    Order,
    OrderClosed,
    OrderStatus,
)
from app.modules.products.adapters.outbound.persistence import SqlProductRepository
from app.modules.products.domain.entities import InsufficientStock
from app.modules.users.domain.entities import Role, User

router = APIRouter(
    prefix="/orders", tags=["orders"],
    responses=error_responses({401: "Missing or invalid access token"}),
)


class OrderCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ItemResponse(BaseModel):
    id: UUID
    product_id: UUID
    quantity: int
    unit_price: Decimal


class OrderResponse(BaseModel):
    id: UUID
    customer_id: UUID
    created_at: datetime
    status: OrderStatus
    total: Decimal
    items: list[ItemResponse]


@router.post(
    "", status_code=201, response_model=OrderResponse,
    responses=error_responses({403: "CUSTOMER role required", 422: "Invalid request"}),
)
def create(
    data: OrderCreate | None = None,
    actor: User = Depends(require_role(Role.CUSTOMER)),
    session: Session = Depends(get_session),
) -> Order:
    order = create_order(SqlOrderRepository(session), actor)
    session.commit()
    return order


@router.get("", response_model=list[OrderResponse])
def catalog(
    actor: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> list[Order]:
    return list_orders(SqlOrderRepository(session), actor)


@router.get(
    "/{id}", response_model=OrderResponse,
    responses=error_responses({
        403: "Insufficient permissions", 404: "Order not found", 422: "Invalid request",
    }),
)
def detail(
    order_id: UUID = Path(alias="id"),
    actor: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> Order:
    try:
        return get_order(SqlOrderRepository(session), actor, order_id)
    except OrderForbidden:
        raise HTTPException(403, "Insufficient permissions") from None
    except OrderNotFound:
        raise HTTPException(404, "Order not found") from None


class ItemCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    product_id: UUID
    quantity: int = Field(strict=True, gt=0)


@router.post(
    "/{id}/items", response_model=OrderResponse,
    responses=error_responses({
        403: "Insufficient permissions", 404: "Order or product not found",
        409: "Order already confirmed", 422: "Invalid quantity or request",
    }),
)
def add_product(
    data: ItemCreate,
    order_id: UUID = Path(alias="id"),
    actor: User = Depends(require_role(Role.CUSTOMER)),
    session: Session = Depends(get_session),
) -> Order:
    try:
        order = add_item(
            SqlOrderRepository(session),
            SqlProductRepository(session),
            actor,
            order_id,
            data.product_id,
            data.quantity,
        )
    except OrderForbidden:
        raise HTTPException(403, "Insufficient permissions") from None
    except OrderNotFound:
        raise HTTPException(404, "Order not found") from None
    except ProductNotFound:
        raise HTTPException(404, "Product not found") from None
    except OrderClosed:
        raise HTTPException(409, "Order already confirmed") from None
    except InvalidQuantity:
        raise HTTPException(422, "Invalid quantity") from None
    session.commit()
    return order


@router.post(
    "/{id}/confirm", response_model=OrderResponse,
    responses=error_responses({
        403: "Insufficient permissions", 404: "Order or product not found",
        409: "Empty order, already confirmed or insufficient stock",
        422: "Invalid request",
    }),
)
def confirm(
    order_id: UUID = Path(alias="id"),
    actor: User = Depends(require_role(Role.CUSTOMER)),
    session: Session = Depends(get_session),
) -> Order:
    try:
        order = confirm_order(
            SqlOrderRepository(session), SqlProductRepository(session), actor, order_id
        )
        session.commit()
    except OrderForbidden:
        session.rollback()
        raise HTTPException(403, "Insufficient permissions") from None
    except OrderNotFound:
        session.rollback()
        raise HTTPException(404, "Order not found") from None
    except ProductNotFound:
        session.rollback()
        raise HTTPException(404, "Product not found") from None
    except EmptyOrder:
        session.rollback()
        raise HTTPException(409, "Order is empty") from None
    except OrderClosed:
        session.rollback()
        raise HTTPException(409, "Order already confirmed") from None
    except InsufficientStock:
        session.rollback()
        raise HTTPException(409, "Insufficient stock") from None
    except Exception:
        session.rollback()
        raise
    return order
