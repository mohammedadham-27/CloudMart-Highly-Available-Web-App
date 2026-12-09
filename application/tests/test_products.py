"""Tests for product listing, search, filtering, and details."""

from extensions import db
from models import Product


def test_products_page(client):

    response = client.get("/products/")

    assert response.status_code == 200
    assert b"CloudMart" in response.data

def test_product_search(client):

    laptop = Product(
        name="Laptop Pro 15",
        description="Professional laptop",
        price=999.99,
        stock_quantity=10,
        category="Electronics"
    )

    mouse = Product(
        name="Wireless Mouse",
        description="Wireless computer mouse",
        price=29.99,
        stock_quantity=20,
        category="Accessories"
    )

    db.session.add_all([laptop, mouse])
    db.session.commit()

    response = client.get("/products/?search=Laptop")

    assert response.status_code == 200
    assert b"Laptop Pro 15" in response.data
    assert b"Wireless Mouse" not in response.data

def test_product_category_filter(client):

    laptop = Product(
        name="Laptop Pro 15",
        description="Professional laptop",
        price=999.99,
        stock_quantity=10,
        category="Electronics"
    )

    chair = Product(
        name="Office Chair",
        description="Comfortable office chair",
        price=199.99,
        stock_quantity=8,
        category="Furniture"
    )

    db.session.add_all([laptop, chair])
    db.session.commit()

    response = client.get("/products/?category=Electronics")

    assert response.status_code == 200
    assert b"Laptop Pro 15" in response.data
    assert b"Office Chair" not in response.data

def test_product_detail(client):

    product = Product(
        name="Gaming Laptop",
        description="High performance gaming laptop",
        price=1499.99,
        stock_quantity=5,
        category="Electronics"
    )

    db.session.add(product)
    db.session.commit()

    response = client.get(f"/products/{product.id}")

    assert response.status_code == 200
    assert b"Gaming Laptop" in response.data
    assert b"High performance gaming laptop" in response.data
