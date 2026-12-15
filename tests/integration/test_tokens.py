import os
from time import time
from uuid import uuid4

import jwt
import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.modules.auth.dependencies import current_user


@pytest.fixture
def protected():
    probe = FastAPI()

    @probe.get("/")
    def identity(user=Depends(current_user)):
        return str(user.id) if user else None

    return TestClient(probe)


def test_login(client, credentials, protected):
    user = client.post("/auth/register", json=credentials).json()
    form = {"username": credentials["email"].upper(), "password": credentials["password"]}
    response = client.post("/auth/token", data=form)
    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"token_type", "access_token"}
    assert body["token_type"] == "bearer"
    token = body["access_token"]
    claims = jwt.decode(token, os.environ["JWT_SECRET_KEY"], algorithms=["HS256"])
    assert set(claims) == {"sub", "exp"}
    assert claims["sub"] == user["id"]
    assert claims["exp"] > time()
    result = protected.get("/", headers={"Authorization": f"Bearer {token}"})
    assert result.json() == user["id"]


@pytest.mark.parametrize("known", [True, False])
def test_invalid_login(client, credentials, known):
    if known:
        client.post("/auth/register", json=credentials)
    form = {"username": credentials["email"], "password": str(uuid4())}
    result = client.post("/auth/token", data=form)
    assert result.status_code == 401
    assert form["password"] not in result.text


def test_invalid_form(client, credentials):
    response = client.post("/auth/token", data={"password": credentials["password"]})
    assert response.status_code == 422
    assert credentials["password"] not in response.text


@pytest.mark.parametrize("case", [
    "missing", "malformed", "signature", "expired", "no_exp", "bad_sub",
    "unknown", "algorithm", "invalid_exp",
])
def test_invalid_token(client, credentials, protected, case):
    user = client.post("/auth/register", json=credentials).json()
    key = os.environ["JWT_SECRET_KEY"]
    claims = {"sub": user["id"], "exp": int(time()) + 60}
    if case == "expired":
        claims["exp"] = int(time()) - 60
    if case == "no_exp":
        del claims["exp"]
    if case == "invalid_exp":
        claims["exp"] = []
    if case == "unknown":
        claims["sub"] = str(uuid4())
    if case == "bad_sub":
        claims["sub"] = "invalid"
    if case == "signature":
        key = key[::-1]
    token = jwt.encode(claims, key, algorithm="HS512" if case == "algorithm" else "HS256")
    if case == "malformed":
        token = "invalid"
    headers = {} if case == "missing" else {"Authorization": f"Bearer {token}"}
    response = protected.get("/", headers=headers)
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
    assert token not in response.text
