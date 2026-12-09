"""Shared factory helpers used by the CloudMart test suite."""

from extensions import db
from models import Order, OrderItem, Product, User


def create_test_product(stock=10):

    product = Product(
        name="Test Laptop",
        description="Laptop for testing",
        price=500,
        stock_quantity=stock,
        category="Electronics"
    )

    db.session.add(product)
    db.session.commit()

    return product

def create_test_user(client):

    user = User(
        username="checkoutuser",
        email="checkout@example.com",
        role="customer"
    )

    user.set_password("CheckoutPassword123")

    db.session.add(user)
    db.session.commit()

    client.post(
        "/auth/login",
        data={
            "email": "checkout@example.com",
            "password": "CheckoutPassword123"
        }
    )

    return user

def create_test_admin(client):

    admin = User(
        username="testadmin",
        email="admin@example.com",
        role="admin"
    )

    admin.set_password("AdminPassword123")

    db.session.add(admin)
    db.session.commit()

    client.post(
        "/auth/login",
        data={
            "email": "admin@example.com",
            "password": "AdminPassword123"
        }
    )

    return admin

def create_test_order(client, status="pending", stock=10):

    user = User(
        username="ordercustomer",
        email="ordercustomer@example.com",
        role="customer"
    )

    user.set_password("OrderPassword123")

    db.session.add(user)
    db.session.commit()

    product = create_test_product(stock=stock)

    from models import OrderItem

    order = Order(
        user_id=user.id,
        total_amount=1000,
        status=status
    )

    db.session.add(order)
    db.session.flush()

    order_item = OrderItem(
        order_id=order.id,
        product_id=product.id,
        quantity=2,
        unit_price=500
    )

    db.session.add(order_item)
    db.session.commit()

    return order, product
