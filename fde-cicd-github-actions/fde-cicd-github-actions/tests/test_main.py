from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Hello from the CI/CD pipeline"}


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_add():
    response = client.get("/add", params={"a": 5, "b": 3})
    assert response.status_code == 200
    assert response.json() == {"result": 8}


def test_invalid_input():
    response = client.get("/add", params={"a": "hello", "b": 3})
    assert response.status_code == 422
