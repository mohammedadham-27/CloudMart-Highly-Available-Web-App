"""Tests for customer orders and checkout."""

from extensions import db
from models import Order, OrderItem, Product, User
from tests.helpers import create_test_product, create_test_user


def test_my_orders_requires_login(client):

    response = client.get("/orders/my-orders")

    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]

def test_user_cannot_access_another_users_order(client):

    user1 = User(
        username="customer1",
        email="customer1@example.com",
        role="customer"
    )

    user1.set_password("CustomerPassword123")

    user2 = User(
        username="customer2",
        email="customer2@example.com",
        role="customer"
    )

    user2.set_password("CustomerPassword123")

    db.session.add_all([user1, user2])
    db.session.commit()

    order = Order(
        user_id=user1.id,
        total_amount=100,
        status="pending"
    )

    db.session.add(order)
    db.session.commit()

    client.post(
        "/auth/login",
        data={
            "email": "customer2@example.com",
            "password": "CustomerPassword123"
        }
    )

    response = client.get(
        f"/orders/my-orders/{order.id}"
    )

    assert response.status_code == 404

def test_checkout_requires_login(client):

    response = client.get("/orders/checkout")

    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]

def test_checkout_rejects_empty_cart(client):

    create_test_user(client)

    response = client.get("/orders/checkout")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/cart/")

def test_checkout_creates_order_and_updates_inventory(client):

    user = create_test_user(client)

    product = create_test_product(stock=10)

    with client.session_transaction() as cart_session:
        cart_session["cart"] = {
            str(product.id): 2
        }

    response = client.post("/orders/checkout")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/orders/my-orders")

    order = Order.query.filter_by(
        user_id=user.id
    ).first()

    assert order is not None
    assert order.status == "pending"
    assert float(order.total_amount) == 1000.00

    assert len(order.items) == 1
    assert order.items[0].quantity == 2
    assert float(order.items[0].unit_price) == 500.00

    updated_product = db.session.get(Product, product.id)

    assert updated_product.stock_quantity == 8

    from models import Inventory

    inventory_record = Inventory.query.filter_by(
        product_id=product.id
    ).first()

    assert inventory_record is not None
    assert inventory_record.change_quantity == -2
    assert inventory_record.reason == f"Order #{order.id}"

    with client.session_transaction() as cart_session:
        assert "cart" not in cart_session

def test_checkout_rejects_insufficient_stock(client):

    create_test_user(client)

    product = create_test_product(stock=1)

    with client.session_transaction() as cart_session:
        cart_session["cart"] = {
            str(product.id): 2
        }

    response = client.post("/orders/checkout")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/cart/")

    assert Order.query.count() == 0

    updated_product = db.session.get(Product, product.id)

    assert updated_product.stock_quantity == 1

    with client.session_transaction() as cart_session:
        assert cart_session["cart"][str(product.id)] == 2
