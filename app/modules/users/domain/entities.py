from dataclasses import dataclass, field
from enum import StrEnum
from uuid import UUID, uuid4


class Role(StrEnum):
    CUSTOMER = "CUSTOMER"
    ADMIN = "ADMIN"


@dataclass(frozen=True)
class User:
    email: str
    password_hash: str = field(repr=False)
    role: Role
    id: UUID = field(default_factory=uuid4)
