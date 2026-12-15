from typing import Protocol
from uuid import UUID

from app.modules.users.domain.entities import Role, User
from app.modules.users.domain.ports import PasswordHasher, UserRepository


class Tokens(Protocol):
    def issue(self, subject: UUID) -> str: ...

    def subject(self, token: str) -> UUID | None: ...


def login(
    users: UserRepository, hasher: PasswordHasher, tokens: Tokens,
    email: str, password: str,
) -> str | None:
    user = users.by_email(email.strip().lower())
    if user is None or not hasher.verify(password, user.password_hash):
        return None
    return tokens.issue(user.id)


def identify(users: UserRepository, tokens: Tokens, token: str) -> User | None:
    subject = tokens.subject(token)
    return users.by_id(subject) if subject else None


def has_role(user: User, required: Role) -> bool:
    return user.role == required
