import os
from time import time

import jwt
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.modules.auth.dependencies import current_user, require_role
from app.modules.users.domain.entities import Role, User


def test_role_from_database_overrides_claim(client, credentials):
    probe = FastAPI()

    @probe.get("/", dependencies=[Depends(require_role(Role.ADMIN))])
    def restricted():
        return {"ok": True}

    http = TestClient(probe)
    admin = client.post("/auth/token", data={
        "username": os.environ["ADMIN_EMAIL"],
        "password": os.environ["ADMIN_PASSWORD"],
    })
    assert admin.status_code == 200
    token = admin.json()["access_token"]
    response = http.get("/", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    user = client.post("/auth/register", json=credentials).json()
    token = jwt.encode(
        {"sub": user["id"], "exp": int(time()) + 60, "role": "ADMIN"},
        os.environ["JWT_SECRET_KEY"], algorithm="HS256",
    )
    response = http.get("/", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403


def test_customer_permission_with_double():
    probe = FastAPI()
    actor = User("actor@example.com", "", Role.ADMIN)
    probe.dependency_overrides[current_user] = lambda: actor

    @probe.get("/", dependencies=[Depends(require_role(Role.CUSTOMER))])
    def restricted():
        return {"ok": True}

    http = TestClient(probe)
    assert http.get("/").status_code == 403
    probe.dependency_overrides[current_user] = lambda: User(actor.email, "", Role.CUSTOMER)
    assert http.get("/").status_code == 200
