from datetime import datetime, timedelta, timezone
from uuid import UUID

import jwt

from app.core.config import TokenSettings

settings = TokenSettings()


class JwtTokens:
    def issue(self, subject: UUID) -> str:
        expiration = datetime.now(timezone.utc) + timedelta(
            minutes=settings.access_token_expire_minutes
        )
        return jwt.encode(
            {"sub": str(subject), "exp": expiration},
            settings.jwt_secret_key.get_secret_value(),
            algorithm=settings.jwt_algorithm,
        )

    def subject(self, token: str) -> UUID | None:
        try:
            claims = jwt.decode(
                token,
                settings.jwt_secret_key.get_secret_value(),
                algorithms=[settings.jwt_algorithm],
                options={"require": ["sub", "exp"]},
            )
            if type(claims["exp"]) is not int or not isinstance(claims["sub"], str):
                return None
            return UUID(claims["sub"])
        except (jwt.InvalidTokenError, ValueError, TypeError, OverflowError):
            return None
