"""Tests for admin authorization and management features."""

from extensions import db
from models import Order, Product, User
from tests.helpers import create_test_admin, create_test_order, create_test_product, create_test_user


def test_admin_dashboard_requires_login(client):

    response = client.get("/admin/dashboard")

    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]

def test_customer_cannot_access_admin_dashboard(client):

    create_test_user(client)

    response = client.get("/admin/dashboard")

    assert response.status_code == 403

def test_admin_can_access_dashboard(client):

    create_test_admin(client)

    response = client.get("/admin/dashboard")

    assert response.status_code == 200

def test_admin_can_view_products_management(client):

    create_test_admin(client)

    response = client.get("/admin/products")

    assert response.status_code == 200

def test_admin_can_add_product(client):

    create_test_admin(client)

    response = client.post(
        "/admin/products/add",
        data={
            "name": "Test Gaming Laptop",
            "description": "High performance gaming laptop",
            "category": "Electronics",
            "price": "1500.00",
            "stock_quantity": "10",
            "image_url": ""
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    product = Product.query.filter_by(
        name="Test Gaming Laptop"
    ).first()

    assert product is not None
    assert product.price == 1500
    assert product.stock_quantity == 10

def test_admin_cannot_add_product_with_invalid_price(client):

    create_test_admin(client)

    response = client.post(
        "/admin/products/add",
        data={
            "name": "Invalid Product",
            "description": "Product with invalid price",
            "category": "Electronics",
            "price": "0",
            "stock_quantity": "5",
            "image_url": ""
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    product = Product.query.filter_by(
        name="Invalid Product"
    ).first()

    assert product is None

def test_admin_can_open_add_product_page(client):

    create_test_admin(client)

    response = client.get("/admin/products/add")

    assert response.status_code == 200

def test_admin_can_open_edit_product_page(client):

    create_test_admin(client)
    product = create_test_product()

    response = client.get(f"/admin/products/{product.id}/edit")

    assert response.status_code == 200

def test_admin_can_edit_product(client):

    create_test_admin(client)
    product = create_test_product()

    response = client.post(
        f"/admin/products/{product.id}/edit",
        data={
            "name": "Updated Laptop",
            "description": "Updated product description",
            "category": "Computers",
            "price": "750.00",
            "image_url": ""
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    updated_product = db.session.get(Product, product.id)

    assert updated_product.name == "Updated Laptop"
    assert updated_product.description == "Updated product description"
    assert updated_product.category == "Computers"
    assert updated_product.price == 750

def test_admin_cannot_edit_product_with_invalid_price(client):

    create_test_admin(client)
    product = create_test_product()

    response = client.post(
        f"/admin/products/{product.id}/edit",
        data={
            "name": "Updated Laptop",
            "description": "Updated description",
            "category": "Electronics",
            "price": "0",
            "image_url": ""
        }
    )

    assert response.status_code == 302

    updated_product = db.session.get(Product, product.id)

    assert updated_product.name == "Test Laptop"
    assert updated_product.price == 500

def test_admin_cannot_edit_nonexistent_product(client):

    create_test_admin(client)

    response = client.get("/admin/products/9999/edit")

    assert response.status_code == 404

def test_admin_can_deactivate_and_activate_product(client):

    create_test_admin(client)
    product = create_test_product()

    assert product.is_active is True

    response = client.post(
        f"/admin/products/{product.id}/toggle-status"
    )

    assert response.status_code == 302

    product = db.session.get(Product, product.id)
    assert product.is_active is False

    response = client.post(
        f"/admin/products/{product.id}/toggle-status"
    )

    assert response.status_code == 302

    product = db.session.get(Product, product.id)
    assert product.is_active is True

def test_admin_can_open_inventory_page(client):

    create_test_admin(client)
    product = create_test_product()

    response = client.get(
        f"/admin/products/{product.id}/inventory"
    )

    assert response.status_code == 200

def test_admin_can_increase_inventory(client):

    create_test_admin(client)
    product = create_test_product(stock=10)

    response = client.post(
        f"/admin/products/{product.id}/inventory",
        data={
            "change_quantity": "5",
            "reason": "New stock delivery"
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    updated_product = db.session.get(Product, product.id)

    assert updated_product.stock_quantity == 15

    from models import Inventory

    record = Inventory.query.filter_by(
        product_id=product.id
    ).first()

    assert record is not None
    assert record.change_quantity == 5
    assert record.reason == "New stock delivery"

def test_admin_can_decrease_inventory(client):

    create_test_admin(client)
    product = create_test_product(stock=10)

    response = client.post(
        f"/admin/products/{product.id}/inventory",
        data={
            "change_quantity": "-3",
            "reason": "Damaged items"
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    updated_product = db.session.get(Product, product.id)

    assert updated_product.stock_quantity == 7

def test_admin_cannot_set_inventory_change_to_zero(client):

    create_test_admin(client)
    product = create_test_product(stock=10)

    response = client.post(
        f"/admin/products/{product.id}/inventory",
        data={
            "change_quantity": "0",
            "reason": "Test adjustment"
        }
    )

    assert response.status_code == 302

    updated_product = db.session.get(Product, product.id)

    assert updated_product.stock_quantity == 10

def test_admin_cannot_decrease_inventory_below_zero(client):

    create_test_admin(client)
    product = create_test_product(stock=5)

    response = client.post(
        f"/admin/products/{product.id}/inventory",
        data={
            "change_quantity": "-10",
            "reason": "Stock correction"
        }
    )

    assert response.status_code == 302

    updated_product = db.session.get(Product, product.id)

    assert updated_product.stock_quantity == 5

def test_admin_inventory_rejects_invalid_quantity(client):

    create_test_admin(client)
    product = create_test_product(stock=10)

    response = client.post(
        f"/admin/products/{product.id}/inventory",
        data={
            "change_quantity": "invalid",
            "reason": "Test adjustment"
        }
    )

    assert response.status_code == 302

    updated_product = db.session.get(Product, product.id)

    assert updated_product.stock_quantity == 10

def test_admin_inventory_requires_reason(client):

    create_test_admin(client)
    product = create_test_product(stock=10)

    response = client.post(
        f"/admin/products/{product.id}/inventory",
        data={
            "change_quantity": "5",
            "reason": ""
        }
    )

    assert response.status_code == 302

    updated_product = db.session.get(Product, product.id)

    assert updated_product.stock_quantity == 10

def test_admin_can_view_inventory_history(client):

    create_test_admin(client)

    response = client.get("/admin/inventory/history")

    assert response.status_code == 200

def test_admin_can_view_order_details(client):

    create_test_admin(client)
    order, product = create_test_order(client)

    response = client.get(f"/admin/orders/{order.id}")

    assert response.status_code == 200

def test_admin_cannot_view_nonexistent_order(client):

    create_test_admin(client)

    response = client.get("/admin/orders/9999")

    assert response.status_code == 404

def test_admin_can_update_order_status(client):

    create_test_admin(client)
    order, product = create_test_order(client)

    response = client.post(
        f"/admin/orders/{order.id}/update-status",
        data={"status": "processing"},
        follow_redirects=True
    )

    assert response.status_code == 200

    updated_order = db.session.get(Order, order.id)

    assert updated_order.status == "processing"

def test_admin_cannot_skip_order_status(client):

    create_test_admin(client)
    order, product = create_test_order(client)

    response = client.post(
        f"/admin/orders/{order.id}/update-status",
        data={"status": "shipped"}
    )

    assert response.status_code == 302

    updated_order = db.session.get(Order, order.id)

    assert updated_order.status == "pending"

def test_admin_cannot_change_nonexistent_order(client):

    create_test_admin(client)

    response = client.post(
        "/admin/orders/9999/update-status",
        data={"status": "processing"}
    )

    assert response.status_code == 404

def test_admin_can_cancel_order_and_restore_stock(client):

    create_test_admin(client)
    order, product = create_test_order(client, stock=8)

    response = client.post(
        f"/admin/orders/{order.id}/update-status",
        data={"status": "cancelled"},
        follow_redirects=True
    )

    assert response.status_code == 200

    updated_order = db.session.get(Order, order.id)
    updated_product = db.session.get(Product, product.id)

    assert updated_order.status == "cancelled"
    assert updated_product.stock_quantity == 10

    from models import Inventory

    record = Inventory.query.filter_by(
        product_id=product.id
    ).first()

    assert record is not None
    assert record.change_quantity == 2
    assert record.reason == f"Order #{order.id} cancellation"

def test_admin_cannot_change_delivered_order_status(client):

    create_test_admin(client)
    order, product = create_test_order(
        client,
        status="delivered"
    )

    response = client.post(
        f"/admin/orders/{order.id}/update-status",
        data={"status": "processing"}
    )

    assert response.status_code == 302

    updated_order = db.session.get(Order, order.id)

    assert updated_order.status == "delivered"
