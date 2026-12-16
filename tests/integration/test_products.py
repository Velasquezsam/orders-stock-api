import os
from decimal import Decimal
from uuid import UUID, uuid4

import pytest
from sqlalchemy import text

from app.core.database import engine

PRODUCT = {"name": "Teclado", "price": "19.90", "stock": 0}


def login(client, email, password):
    response = client.post("/auth/token", data={"username": email, "password": password})
    assert response.status_code == 200
    return {"Authorization": "Bearer " + response.json()["access_token"]}


@pytest.fixture
def admin(client):
    return login(client, os.environ["ADMIN_EMAIL"], os.environ["ADMIN_PASSWORD"])


@pytest.fixture
def customer(client, credentials):
    assert client.post("/auth/register", json=credentials).status_code == 201
    return login(client, **credentials)


def test_create_product(client, admin):
    response = client.post("/products", json=PRODUCT, headers=admin)
    assert response.status_code == 201
    product = response.json()
    assert UUID(product["id"]).version == 4
    assert product == {**PRODUCT, "description": None, "id": product["id"]}
    with engine.connect() as connection:
        row = connection.execute(
            text("SELECT price, stock FROM products WHERE id = :id"),
            {"id": product["id"]},
        ).one()
        assert row == (Decimal("19.90"), 0)


def test_customer_cannot_create_product(client, customer):
    response = client.post("/products", json=PRODUCT, headers=customer)
    assert response.status_code == 403


def test_anonymous_cannot_create_product(client):
    assert client.post("/products", json=PRODUCT).status_code == 401


@pytest.mark.parametrize("invalid", [
    {"name": "  "}, {"price": 0}, {"price": -1}, {"price": "0.001"},
    {"stock": -1}, {"stock": 1.2}, {"stock": True}, {"id": str(uuid4())},
])
def test_invalid_product(client, admin, invalid):
    response = client.post("/products", json=PRODUCT | invalid, headers=admin)
    assert response.status_code == 422


@pytest.mark.parametrize("role", ["admin", "customer"])
def test_list_products(client, admin, role, request):
    headers = request.getfixturevalue(role)
    response = client.post("/products", json=PRODUCT, headers=admin)
    product = response.json()
    catalog = client.get("/products", headers=headers)
    assert catalog.status_code == 200
    assert product in catalog.json()


@pytest.mark.parametrize("role", ["admin", "customer"])
def test_get_product(client, admin, role, request):
    headers = request.getfixturevalue(role)
    payload = PRODUCT | {"price": 12.3, "stock": 8, "description": "USB"}
    created = client.post("/products", json=payload, headers=admin).json()
    response = client.get(f"/products/{created['id']}", headers=headers)
    assert response.status_code == 200
    assert response.json() == created
    assert created["price"] == "12.30"
    assert created["description"] == "USB"
    assert created["stock"] == 8


@pytest.mark.parametrize("path", ["/products", f"/products/{uuid4()}"])
def test_catalog_requires_token(client, path):
    assert client.get(path).status_code == 401


def test_get_product_errors(client, customer):
    missing = client.get(f"/products/{uuid4()}", headers=customer)
    assert missing.status_code == 404
    assert client.get("/products/invalid", headers=customer).status_code == 422
