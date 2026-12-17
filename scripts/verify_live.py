"""Prueba de humo sobre la API local activa. Crea datos únicos de demostración."""
import json
import os
import sys
from decimal import Decimal
from secrets import token_hex
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from uuid import uuid4

BASE = "http://127.0.0.1:8000"


def require(condition, label):
    if not condition:
        raise AssertionError(label)
    print(f"OK - {label}", flush=True)


def call(method, path, expected, token=None, payload=None, form=None):
    headers = {"Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode()
    if form is not None:
        headers["Content-Type"] = "application/x-www-form-urlencoded"
        data = urlencode(form).encode()
    request = Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with urlopen(request, timeout=30) as response:
            status, raw = response.status, response.read()
    except HTTPError as error:
        status, raw = error.code, error.read()
    require(status == expected, f"{method} {path}: esperado {expected}, recibido {status}")
    return json.loads(raw) if raw else None


def login(email, password):
    return call("POST", "/auth/token", 200, form={"username": email, "password": password})["access_token"]


def admin_login():
    return login(os.environ["ADMIN_EMAIL"], os.environ["ADMIN_PASSWORD"])


def new_customer():
    email, password = f"smoke-{uuid4()}@example.com", token_hex(20)
    user = call("POST", "/auth/register", 201, payload={"email": email, "password": password})
    require(user["role"] == "CUSTOMER" and "password_hash" not in user, "Registro seguro CUSTOMER")
    call("POST", "/auth/register", 409, payload={"email": email, "password": password})
    call("POST", "/auth/token", 401, form={"username": email, "password": password + "wrong"})
    return login(email, password)


def verify_saved(pid, oid):
    admin = admin_login()
    order = call("GET", f"/orders/{oid}", 200, admin)
    product = call("GET", f"/products/{pid}", 200, admin)
    require(order["status"] == "CONFIRMED" and Decimal(order["total"]) == Decimal("76.50"), "Pedido confirmado persistido")
    require(product["stock"] == 7, "Stock 7 persistido")
    print("VERIFICACION DE PERSISTENCIA APROBADA")


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "--check":
        verify_saved(sys.argv[2], sys.argv[3])
        return
    if len(sys.argv) != 1:
        raise SystemExit("Uso: verify_live.py [--check PRODUCT_UUID ORDER_UUID]")
    schema = call("GET", "/openapi.json", 200)
    require("/orders/{id}/confirm" in schema["paths"], "Ruta de confirmacion disponible")
    call("GET", "/products", 401)
    admin = admin_login()
    product = {"name": f"Teclado prueba {uuid4()}", "description": "Smoke test", "price": "25.50", "stock": 10}
    created = call("POST", "/products", 201, admin, product)
    pid = created["id"]
    for name in [product["name"], product["name"].upper(), f"  {product['name']}  "]:
        call("POST", "/products", 409, admin, product | {"name": name, "stock": 99})
    call("POST", "/auth/register", 422, payload={"email": f"{uuid4()}@example.com", "password": token_hex(20), "role": "ADMIN"})
    customer, other = new_customer(), new_customer()
    require(any(p["id"] == pid for p in call("GET", "/products", 200, customer)), "Producto visible en catalogo")
    call("POST", "/products", 403, customer, product)
    call("POST", "/orders", 403, admin)
    order = call("POST", "/orders", 201, customer)
    oid = order["id"]
    path = f"/orders/{oid}"
    require(order["status"] == "PENDING" and Decimal(order["total"]) == 0, "Pedido inicial vacio")
    call("POST", path + "/confirm", 409, customer)
    item = {"product_id": pid, "quantity": 3}
    for q in [0, -1]:
        call("POST", path + "/items", 422, customer, item | {"quantity": q})
    call("GET", path, 403, other)
    call("POST", path + "/items", 403, other, item)
    call("POST", path + "/confirm", 403, other)
    call("POST", path + "/confirm", 403, admin)
    before = call("POST", path + "/items", 200, customer, item)
    require(Decimal(before["total"]) == Decimal("76.50"), "Total exacto RN-06")
    require(call("GET", f"/products/{pid}", 200, customer)["stock"] == 10, "Sin descuento antes de confirmar")
    confirmed = call("POST", path + "/confirm", 200, customer)
    require(confirmed["status"] == "CONFIRMED" and Decimal(confirmed["total"]) == Decimal("76.50"), "Confirmacion correcta")
    call("POST", path + "/confirm", 409, customer)
    call("POST", path + "/items", 409, customer, item)
    second = call("POST", "/orders", 201, customer)
    second_path = f"/orders/{second['id']}"
    call("POST", second_path + "/items", 200, customer, item | {"quantity": 8})
    call("POST", second_path + "/confirm", 409, customer)
    require(call("GET", second_path, 200, customer)["status"] == "PENDING", "Falta de stock conserva pedido PENDING")
    require(call("GET", f"/products/{pid}", 200, customer)["stock"] == 7, "Inventario correcto despues de rechazos")
    require(call("GET", "/orders", 200, other) == [], "Otro cliente no ve pedidos ajenos")
    require(any(o["id"] == oid for o in call("GET", "/orders", 200, admin)), "ADMIN consulta pedidos")
    print("PRUEBA FUNCIONAL APROBADA")
    print(f"PRODUCT_UUID={pid}\nORDER_UUID={oid}")


if __name__ == "__main__":
    main()
