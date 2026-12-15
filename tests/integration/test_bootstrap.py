from secrets import token_hex

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.core.database import engine
from app.main import app


def lookup(email):
    with engine.connect() as connection:
        return connection.execute(
            text("SELECT id, role, password_hash FROM users WHERE email=:email"),
            {"email": email},
        ).one_or_none()


def test_bootstrap_admin_idempotent(monkeypatch, credentials):
    email = credentials["email"]
    monkeypatch.setenv("ADMIN_EMAIL", email)
    with TestClient(app):
        initial = lookup(email)
        assert initial is not None
        assert initial.role == "ADMIN"
    monkeypatch.setenv("ADMIN_PASSWORD", token_hex(24))
    with TestClient(app):
        unchanged = lookup(email) == initial
        assert unchanged


def test_bootstrap_admin_conflict(monkeypatch, credentials):
    with TestClient(app) as client:
        assert client.post("/auth/register", json=credentials).status_code == 201
    monkeypatch.setenv("ADMIN_EMAIL", credentials["email"].upper())
    with pytest.raises(RuntimeError, match="CUSTOMER"):
        with TestClient(app):
            pass
    assert lookup(credentials["email"]).role == "CUSTOMER"
