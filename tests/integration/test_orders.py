import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from decimal import Decimal
from secrets import token_hex
from threading import Barrier
from uuid import UUID, uuid4

import pytest
from sqlalchemy import text

from app.core.database import engine


def login(client, email, password):
    response = client.post("/auth/token", data={"username": email, "password": password})
    assert response.status_code == 200
    return {"Authorization": "Bearer " + response.json()["access_token"]}


@pytest.fixture
def admin(client):
    return login(client, os.environ["ADMIN_EMAIL"], os.environ["ADMIN_PASSWORD"])


def register(client):
    credentials = {"email": f"{uuid4()}@example.com", "password": token_hex(20)}
    user = client.post("/auth/register", json=credentials)
    assert user.status_code == 201
    return user.json()["id"], login(client, **credentials)


@pytest.fixture
def owner(client):
    return register(client)[1]


def test_create_order(client):
    customer_id, headers = register(client)
    response = client.post("/orders", headers=headers)
    assert response.status_code == 201, response.status_code
    order = response.json()
    assert UUID(order["id"]).version == 4
    assert datetime.fromisoformat(order["created_at"]).utcoffset() == timedelta(0)
    assert order["customer_id"] == customer_id
    assert order["status"] == "PENDING"
    assert order["items"] == []
    assert order["total"] == "0.00"
    with engine.connect() as connection:
        row = connection.execute(
            text("SELECT customer_id, total FROM orders WHERE id=:id"), {"id": order["id"]}
        ).one()
        assert row == (UUID(customer_id), Decimal("0.00"))


def test_create_permissions(client, admin):
    assert client.post("/orders").status_code == 401
    assert client.post("/orders", headers=admin).status_code == 403


def test_cannot_supply_order_fields(client, owner):
    fake = {"customer_id": str(uuid4()), "status": "CONFIRMED", "total": "5.00"}
    assert client.post("/orders", headers=owner, json=fake).status_code == 422


@pytest.fixture
def order(client, owner):
    response = client.post("/orders", headers=owner)
    assert response.status_code == 201
    return response.json()


def test_list_by_role(client, admin, owner, order):
    _, other = register(client)
    second = client.post("/orders", headers=other).json()
    for headers, expected in [(owner, order), (other, second)]:
        result = client.get("/orders", headers=headers)
        assert result.status_code == 200, result.status_code
        assert result.json() == [expected]
    all_orders = client.get("/orders", headers=admin).json()
    assert order in all_orders and second in all_orders


def test_read_order(client, admin, owner, order):
    path = f"/orders/{order['id']}"
    for headers in (owner, admin):
        response = client.get(path, headers=headers)
        assert response.status_code == 200, response.status_code
        assert response.json() == order


def test_cannot_read_foreign_order(client, order):
    _, other = register(client)
    response = client.get(f"/orders/{order['id']}", headers=other)
    assert response.status_code == 403, response.status_code


def test_read_errors(client, owner):
    path = f"/orders/{uuid4()}"
    assert client.get("/orders").status_code == 401
    assert client.get(path).status_code == 401
    assert client.get(path, headers=owner).status_code == 404
    assert client.get("/orders/invalid", headers=owner).status_code == 422


def product(client, admin, price="10.25", stock=1):
    response = client.post(
        "/products", headers=admin, json={"name": "Item", "price": price, "stock": stock}
    )
    assert response.status_code == 201
    return response.json()["id"]


def add(client, headers, order, product_id, quantity):
    return client.post(
        f"/orders/{order['id']}/items",
        headers=headers,
        json={"product_id": product_id, "quantity": quantity},
    )


def test_repeat_product(client, admin, owner, order):
    pid = product(client, admin)
    first = add(client, owner, order, pid, 2)
    assert first.status_code == 200, first.status_code
    item = first.json()["items"][0]
    assert UUID(item["id"]).version == 4
    assert item["unit_price"] == "10.25"
    with engine.begin() as conn:
        conn.execute(text("UPDATE products SET price=15 WHERE id=:id"), {"id": pid})
    result = add(client, owner, order, pid, 3)
    assert result.status_code == 200
    assert result.json()["items"] == [item | {"quantity": 5}]
    assert client.get(f"/products/{pid}", headers=owner).json()["stock"] == 1
    assert client.get(f"/orders/{order['id']}", headers=owner).json() == result.json()


@pytest.mark.parametrize("quantity", [0, -1, True, 1.5, "2", None])
def test_invalid_quantity(client, owner, order, quantity):
    response = add(client, owner, order, str(uuid4()), quantity)
    assert response.status_code == 422, response.status_code


def test_item_permissions(client, owner, admin, order):
    _, other = register(client)
    pid = product(client, admin)
    for headers, status in [({}, 401), (other, 403), (admin, 403)]:
        response = add(client, headers, order, pid, 1)
        assert response.status_code == status, response.status_code
    assert client.get(f"/orders/{order['id']}", headers=owner).json() == order


def test_add_to_confirmed(client, owner, admin, order):
    pid = product(client, admin)
    with engine.begin() as conn:
        conn.execute(
            text("UPDATE orders SET status='CONFIRMED' WHERE id=:id"),
            {"id": order["id"]},
        )
    response = add(client, owner, order, pid, 1)
    assert response.status_code == 409, response.status_code
    assert client.get(f"/orders/{order['id']}", headers=owner).json()["items"] == []


def test_missing_item_resources(client, owner, order):
    assert add(client, owner, order, str(uuid4()), 1).status_code == 404
    missing = {"id": str(uuid4())}
    assert add(client, owner, missing, str(uuid4()), 1).status_code == 404
    assert client.get(f"/orders/{order['id']}", headers=owner).json() == order


def test_persisted_total(client, order, owner, admin):
    first = product(client, admin)
    second = product(client, admin, "0.10", 0)
    add(client, owner, order, first, 1)
    add(client, owner, order, second, 3)
    result = add(client, owner, order, first, 1).json()
    assert result["total"] == "20.80", result["total"]
    assert len(result["items"]) == 2
    assert client.get("/orders", headers=owner).json() == [result]
    assert client.get(f"/orders/{order['id']}", headers=admin).json() == result
    with engine.connect() as conn:
        total = conn.scalar(
            text("SELECT total FROM orders WHERE id=:id"), {"id": order["id"]}
        )
        assert total == Decimal("20.80")
    for pid, stock in [(first, 1), (second, 0)]:
        assert client.get(f"/products/{pid}", headers=owner).json()["stock"] == stock


def test_concurrent_additions(client, owner, order, admin):
    pid = product(client, admin)
    ready = Barrier(2)

    def submit(quantity):
        ready.wait(timeout=10)
        return add(client, owner, order, pid, quantity).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(submit, [2, 3])) == [200, 200]
    saved = client.get(f"/orders/{order['id']}", headers=owner).json()
    assert len(saved["items"]) == 1
    assert saved["items"][0]["quantity"] == 5
    assert saved["total"] == "51.25"
    assert client.get(f"/products/{pid}", headers=owner).json()["stock"] == 1


def test_item_input_and_overflow(client, owner, order, admin):
    pid = product(client, admin)
    path = f"/orders/{order['id']}/items"
    forged = {"product_id": pid, "quantity": 1, "unit_price": "0.01"}
    assert client.post(path, headers=owner, json=forged).status_code == 422
    before = add(client, owner, order, pid, 1).json()
    assert add(client, owner, order, pid, 2_147_483_647).status_code == 422
    assert client.get(f"/orders/{order['id']}", headers=owner).json() == before
