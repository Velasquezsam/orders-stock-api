import os
from decimal import Decimal
from uuid import UUID, uuid4

import pytest
from sqlalchemy import text

from app.core.database import engine


@pytest.fixture
def product_data():
    return {"name": f"Teclado {uuid4()}", "price": "19.90", "stock": 0}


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


def test_create_product(client, admin, product_data):
    response = client.post("/products", json=product_data, headers=admin)
    assert response.status_code == 201
    product = response.json()
    assert UUID(product["id"]).version == 4
    assert product == {**product_data, "description": None, "id": product["id"]}
    with engine.connect() as connection:
        row = connection.execute(
            text("SELECT price, stock FROM products WHERE id = :id"),
            {"id": product["id"]},
        ).one()
        assert row == (Decimal("19.90"), 0)


def test_customer_cannot_create_product(client, customer, product_data):
    response = client.post("/products", json=product_data, headers=customer)
    assert response.status_code == 403


def test_anonymous_cannot_create_product(client, product_data):
    assert client.post("/products", json=product_data).status_code == 401


@pytest.mark.parametrize("invalid", [
    {"name": "  "}, {"name": "x" * 201}, {"price": 0}, {"price": -1}, {"price": "0.001"},
    {"stock": -1}, {"stock": 1.2}, {"stock": True}, {"id": str(uuid4())},
])
def test_invalid_product(client, admin, invalid, product_data):
    response = client.post("/products", json=product_data | invalid, headers=admin)
    assert response.status_code == 422


@pytest.mark.parametrize("role", ["admin", "customer"])
def test_list_products(client, admin, role, request, product_data):
    headers = request.getfixturevalue(role)
    response = client.post("/products", json=product_data, headers=admin)
    product = response.json()
    catalog = client.get("/products", headers=headers)
    assert catalog.status_code == 200
    assert product in catalog.json()


@pytest.mark.parametrize("role", ["admin", "customer"])
def test_get_product(client, admin, role, request, product_data):
    headers = request.getfixturevalue(role)
    payload = product_data | {"price": 12.3, "stock": 8, "description": "USB"}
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


@pytest.mark.parametrize("variant", ["exact", "upper", "spaces"])
def test_duplicate_product_name(client, admin, product_data, variant):
    created = client.post("/products", json=product_data, headers=admin)
    assert created.status_code == 201
    name = product_data["name"]
    name = {"exact": name, "upper": name.upper(), "spaces": f"  {name}  "}[variant]
    duplicate = client.post("/products", json=product_data | {"name": name, "stock": 99}, headers=admin)
    assert duplicate.status_code == 409
    assert duplicate.json() == {"detail": "A product with this name already exists"}
    pid = created.json()["id"]
    assert client.get(f"/products/{pid}", headers=admin).json() == created.json()
    with engine.connect() as conn:
        assert conn.scalar(text("SELECT count(*) FROM products WHERE name_key = lower(btrim(:name))"), {"name": name}) == 1


def test_concurrent_duplicate_product(client, admin, product_data):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    ready = Barrier(2)

    def submit(name):
        ready.wait(timeout=10)
        return client.post("/products", json=product_data | {"name": name}, headers=admin).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        statuses = list(pool.map(submit, [product_data["name"], product_data["name"].upper()]))
    assert sorted(statuses) == [201, 409]
