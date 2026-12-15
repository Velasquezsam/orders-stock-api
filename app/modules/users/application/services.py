from app.modules.users.domain.entities import Role, User
from app.modules.users.domain.ports import PasswordHasher, UserRepository


class DuplicateEmail(Exception):
    pass


def register_customer(
    users: UserRepository, hasher: PasswordHasher, email: str, password: str
) -> User:
    user = User(email.strip().lower(), hasher.hash(password), Role.CUSTOMER)
    if not users.add(user):
        raise DuplicateEmail
    return user


def ensure_admin(
    users: UserRepository, hasher: PasswordHasher, email: str, password: str
) -> None:
    email = email.strip().lower()
    existing = users.by_email(email)
    if existing is None:
        if users.add(User(email, hasher.hash(password), Role.ADMIN)):
            return
        existing = users.by_email(email)
    if existing is None or existing.role != Role.ADMIN:
        raise RuntimeError("Configured ADMIN email belongs to a CUSTOMER")
