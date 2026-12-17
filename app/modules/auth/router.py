from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr
from sqlmodel import Session

from app.core.database import get_session
from app.core.http_errors import error_responses
from app.modules.auth.adapters.outbound.tokens import JwtTokens
from app.modules.auth.application.services import login
from app.modules.auth.dependencies import unauthorized
from app.modules.auth.adapters.outbound.hashing import password_hasher
from app.modules.users.adapters.outbound.persistence import SqlUserRepository
from app.modules.users.application.services import DuplicateEmail, register_customer
from app.modules.users.domain.entities import Role

router = APIRouter(prefix="/auth", tags=["auth"])


class Registration(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: EmailStr
    password: SecretStr = Field(min_length=1)


class PublicUser(BaseModel):
    id: UUID
    email: str
    role: Role


@router.post(
    "/register", status_code=201,
    responses=error_responses({409: "Email already registered", 422: "Invalid request"}),
)
def register(data: Registration, session: Session = Depends(get_session)) -> PublicUser:
    try:
        user = register_customer(
            SqlUserRepository(session), password_hasher, str(data.email),
            data.password.get_secret_value(),
        )
    except DuplicateEmail:
        raise HTTPException(409, "Email already registered") from None
    session.commit()
    return PublicUser(id=user.id, email=user.email, role=user.role)


class AccessToken(BaseModel):
    access_token: str
    token_type: str = "bearer"


@router.post(
    "/token",
    responses=error_responses({401: "Invalid credentials", 422: "Invalid request"}),
)
def token(
    form: OAuth2PasswordRequestForm = Depends(),
    session: Session = Depends(get_session),
) -> AccessToken:
    access_token = login(
        SqlUserRepository(session), password_hasher, JwtTokens(),
        form.username, form.password,
    )
    if access_token is None:
        raise unauthorized()
    return AccessToken(access_token=access_token)
