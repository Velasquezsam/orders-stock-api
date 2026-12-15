from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlmodel import Session


def test_openapi_available():
    from app.main import app

    with TestClient(app) as client:
        response = client.get("/openapi.json")
        assert response.status_code == 200
        assert response.json()["info"]["title"] == "Orders Stock API"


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
