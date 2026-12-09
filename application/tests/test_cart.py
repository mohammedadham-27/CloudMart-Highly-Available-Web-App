"""Tests for shopping cart behavior."""

from tests.helpers import create_test_product


def test_view_empty_cart(client):

    response = client.get("/cart/")

    assert response.status_code == 200

def test_add_product_to_cart(client):

    product = create_test_product()

    response = client.post(
        f"/cart/add/{product.id}"
    )

    assert response.status_code == 302

    with client.session_transaction() as cart_session:
        assert cart_session["cart"][str(product.id)] == 1

def test_cannot_add_out_of_stock_product(client):

    product = create_test_product(stock=0)

    response = client.post(
        f"/cart/add/{product.id}"
    )

    assert response.status_code == 302

    with client.session_transaction() as cart_session:
        assert str(product.id) not in cart_session.get("cart", {})

def test_cannot_add_more_than_available_stock(client):

    product = create_test_product(stock=1)

    client.post(f"/cart/add/{product.id}")
    response = client.post(f"/cart/add/{product.id}")

    assert response.status_code == 302

    with client.session_transaction() as cart_session:
        assert cart_session["cart"][str(product.id)] == 1

def test_update_cart_quantity(client):

    product = create_test_product(stock=10)

    client.post(f"/cart/add/{product.id}")

    response = client.post(
        f"/cart/update/{product.id}",
        data={"quantity": "3"}
    )

    assert response.status_code == 302

    with client.session_transaction() as cart_session:
        assert cart_session["cart"][str(product.id)] == 3

def test_update_cart_rejects_invalid_quantity(client):

    product = create_test_product()

    client.post(f"/cart/add/{product.id}")

    response = client.post(
        f"/cart/update/{product.id}",
        data={"quantity": "0"}
    )

    assert response.status_code == 302

    with client.session_transaction() as cart_session:
        assert cart_session["cart"][str(product.id)] == 1

def test_remove_product_from_cart(client):

    product = create_test_product()

    client.post(f"/cart/add/{product.id}")

    response = client.post(
        f"/cart/remove/{product.id}"
    )

    assert response.status_code == 302

    with client.session_transaction() as cart_session:
        assert str(product.id) not in cart_session.get("cart", {})
