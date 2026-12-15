import os
from secrets import token_hex
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient

os.environ.update(
    ADMIN_EMAIL=f"{uuid4()}@example.com",
    ADMIN_PASSWORD=token_hex(24),
    JWT_SECRET_KEY=token_hex(32),
)


@pytest.fixture(scope="session", autouse=True)
def isolated_database():
    from app.core.database import engine

    if (engine.url.host, engine.url.database) != ("db-test", "orders_stock_test"):
        pytest.exit("Run tests with compose.test.yml")
    command.upgrade(Config("alembic.ini"), "head")


@pytest.fixture
def credentials():
    return {"email": f"{uuid4()}@example.com", "password": token_hex(20)}


@pytest.fixture
def client():
    from app.main import app

    with TestClient(app) as http:
        yield http
