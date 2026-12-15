from uuid import UUID

from sqlalchemy import CheckConstraint
from sqlalchemy.dialects.postgresql import insert
from sqlmodel import Field, Session, SQLModel, select

from app.modules.users.domain.entities import Role, User


class UserRow(SQLModel, table=True):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("role IN ('ADMIN', 'CUSTOMER')", name="ck_users_role"),
    )

    id: UUID = Field(primary_key=True)
    email: str = Field(unique=True)
    password_hash: str = Field(repr=False)
    role: str


class SqlUserRepository:
    def __init__(self, session: Session):
        self.session = session

    def add(self, user: User) -> bool:
        statement = (
            insert(UserRow)
            .values(
                id=user.id,
                email=user.email,
                password_hash=user.password_hash,
                role=user.role.value,
            )
            .on_conflict_do_nothing(index_elements=["email"])
            .returning(UserRow.id)
        )
        return self.session.execute(statement).scalar_one_or_none() is not None

    @staticmethod
    def _to_user(row: UserRow | None) -> User | None:
        if row is None:
            return None
        return User(row.email, row.password_hash, Role(row.role), row.id)

    def by_email(self, email: str) -> User | None:
        row = self.session.exec(select(UserRow).where(UserRow.email == email)).one_or_none()
        return self._to_user(row)

    def by_id(self, user_id: UUID) -> User | None:
        return self._to_user(self.session.get(UserRow, user_id))
