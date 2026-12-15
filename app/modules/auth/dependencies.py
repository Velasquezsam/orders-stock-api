from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import Session

from app.core.database import get_session
from app.modules.auth.adapters.outbound.tokens import JwtTokens
from app.modules.auth.application.services import has_role, identify
from app.modules.users.adapters.outbound.persistence import SqlUserRepository
from app.modules.users.domain.entities import Role, User

oauth2 = OAuth2PasswordBearer(tokenUrl="/auth/token")


def unauthorized() -> HTTPException:
    return HTTPException(401, "Invalid credentials", headers={"WWW-Authenticate": "Bearer"})


def current_user(
    token: str = Depends(oauth2), session: Session = Depends(get_session)
) -> User:
    user = identify(SqlUserRepository(session), JwtTokens(), token)
    if user is None:
        raise unauthorized()
    return user


def require_role(role: Role):
    def authorize(user: User = Depends(current_user)) -> User:
        if not has_role(user, role):
            raise HTTPException(403, "Insufficient permissions")
        return user

    return authorize
