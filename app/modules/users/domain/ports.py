from typing import Protocol
from uuid import UUID

from app.modules.users.domain.entities import User


class UserRepository(Protocol):
    def by_id(self, user_id: UUID) -> User | None: ...

    def by_email(self, email: str) -> User | None: ...

    def add(self, user: User) -> bool: ...


class PasswordHasher(Protocol):
    def verify(self, password: str, hash: str) -> bool: ...

    def hash(self, password: str) -> str: ...
