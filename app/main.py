from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlmodel import Session

from app.core.config import AdminSettings
from app.core.database import engine
from app.modules.auth.adapters.outbound.hashing import password_hasher
from app.modules.auth.router import router as auth_router
from app.modules.orders.router import router as orders_router
from app.modules.products.router import router as products_router
from app.modules.users.adapters.outbound.persistence import SqlUserRepository
from app.modules.users.application.services import ensure_admin


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    admin = AdminSettings()
    try:
        with Session(engine) as session, session.begin():
            ensure_admin(
                SqlUserRepository(session),
                password_hasher,
                str(admin.admin_email),
                admin.admin_password.get_secret_value(),
            )
        yield
    finally:
        engine.dispose()


app = FastAPI(title="Orders Stock API", lifespan=lifespan)
app.include_router(auth_router)
app.include_router(products_router)
app.include_router(orders_router)


@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": "Invalid request"})
