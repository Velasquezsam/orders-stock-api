from uuid import UUID

import pytest
from pwdlib import PasswordHash
from sqlalchemy import text

from app.core.database import engine


def test_register_customer(client, credentials):
    response = client.post("/auth/register", json=credentials)
    assert response.status_code == 201
    user = response.json()
    assert set(user) == {"id", "email", "role"}
    assert UUID(user["id"]).version == 4
    assert user["role"] == "CUSTOMER"
    assert user["email"] == credentials["email"]
    with engine.connect() as conn:
        stored = conn.scalar(
            text("SELECT password_hash FROM users WHERE id = :id"), {"id": user["id"]}
        )
    assert stored.startswith("$argon2id$")
    assert PasswordHash.recommended().verify(credentials["password"], stored)


def test_register_duplicate(client, credentials):
    client.post("/auth/register", json=credentials)
    credentials["email"] = credentials["email"].upper()
    assert client.post("/auth/register", json=credentials).status_code == 409


@pytest.mark.parametrize("field", [{"role": "ADMIN"}, {"password": ""}, {"email": "bad"}])
def test_register_rejects_invalid_input(client, credentials, field):
    response = client.post("/auth/register", json=credentials | field)
    assert response.status_code == 422
    assert credentials["password"] not in response.text
    assert "input" not in response.text
