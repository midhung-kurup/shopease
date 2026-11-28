
import pytest
import database
from app import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    test_db = tmp_path / "test_shopease.db"

    monkeypatch.setattr(database, "DATABASE", test_db)

    database.init_db()

    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


def test_homepage(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Featured Products" in response.data


def test_product_details(client):
    response = client.get("/product/1")
    assert response.status_code == 200
    assert b"Wireless Headphones" in response.data


def test_invalid_product(client):
    response = client.get("/product/999")
    assert response.status_code == 404


def test_add_to_cart(client):
    response = client.post(
        "/add-to-cart/1",
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Wireless Headphones" in response.data


def test_empty_cart(client):
    response = client.get("/cart")
    assert response.status_code == 200
    assert b"Your cart is empty" in response.data


def test_demo_checkout(client):
    client.post("/add-to-cart/1")

    response = client.post(
        "/checkout",
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Order Confirmed" in response.data

