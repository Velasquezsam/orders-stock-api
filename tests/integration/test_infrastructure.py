from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlmodel import Session


def test_openapi_available():
    from app.main import app

    with TestClient(app) as client:
        response = client.get("/openapi.json")
        assert response.status_code == 200
        schema = response.json()
        assert schema["info"]["title"] == "Orders Stock API"
        expected_errors = {
            ("/auth/register", "post"): {409, 422},
            ("/auth/token", "post"): {401, 422},
            ("/products", "post"): {401, 403, 409, 422},
            ("/products", "get"): {401},
            ("/products/{id}", "get"): {401, 404, 422},
            ("/orders", "post"): {401, 403, 422},
            ("/orders", "get"): {401},
            ("/orders/{id}", "get"): {401, 403, 404, 422},
            ("/orders/{id}/items", "post"): {401, 403, 404, 409, 422},
            ("/orders/{id}/confirm", "post"): {401, 403, 404, 409, 422},
        }
        for (path, method), codes in expected_errors.items():
            responses = schema["paths"][path][method]["responses"]
            for code in codes:
                error = responses[str(code)]
                assert error["description"]
                assert error["content"]["application/json"]["schema"]["$ref"] == (
                    "#/components/schemas/ErrorResponse"
                )
        detail = schema["components"]["schemas"]["ErrorResponse"]["properties"]["detail"]
        assert detail["type"] == "string"


def test_session_uses_isolated_postgres():
    from app.core.database import engine, get_session

    assert engine.url.host == "db-test"
    assert engine.url.database == "orders_stock_test"
    sessions = get_session()
    try:
        session = next(sessions)
        assert isinstance(session, Session)
        database = session.exec(text("SELECT current_database()")).scalar_one()
        assert database == "orders_stock_test"
    finally:
        sessions.close()
    assert not session.in_transaction()
