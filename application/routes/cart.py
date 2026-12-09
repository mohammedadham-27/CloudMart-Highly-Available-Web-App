
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

from models import Product


cart_bp = Blueprint(
    "cart",
    __name__,
    url_prefix="/cart"
)


def get_valid_cart():

    cart = session.get("cart", {})

    if not isinstance(cart, dict):
        session["cart"] = {}
        return {}

    cleaned_cart = {}

    for product_id, quantity in cart.items():

        try:
            product_id = int(product_id)
            quantity = int(quantity)

        except (ValueError, TypeError):
            continue

        if quantity <= 0:
            continue

        product = Product.query.filter_by(
            id=product_id,
            is_active=True
        ).first()

        if not product or product.stock_quantity <= 0:
            continue

        if quantity > product.stock_quantity:
            quantity = product.stock_quantity

        cleaned_cart[str(product_id)] = quantity

    if cleaned_cart != cart:
        session["cart"] = cleaned_cart

    return cleaned_cart


@cart_bp.route("/")
def view_cart():

    cart = get_valid_cart()

    cart_items = []
    total = 0

    for product_id, quantity in cart.items():

        product = Product.query.get(int(product_id))

        if not product:
            continue

        subtotal = product.price * quantity

        cart_items.append({
            "product": product,
            "quantity": quantity,
            "subtotal": subtotal
        })

        total += subtotal

    return render_template(
        "cart/cart.html",
        cart_items=cart_items,
        total=total
    )


@cart_bp.route("/add/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):

    product = Product.query.filter_by(
        id=product_id,
        is_active=True
    ).first_or_404()

    if product.stock_quantity <= 0:
        flash("This product is out of stock.", "error")
        return redirect(url_for("products.product_list"))

    cart = get_valid_cart()

    current_quantity = cart.get(str(product_id), 0)

    if current_quantity >= product.stock_quantity:
        flash("Not enough stock available.", "error")
        return redirect(url_for("cart.view_cart"))

    cart[str(product_id)] = current_quantity + 1
    session["cart"] = cart

    flash("Product added to cart successfully!", "success")

    return redirect(url_for("cart.view_cart"))


@cart_bp.route("/update/<int:product_id>", methods=["POST"])
def update_cart(product_id):

    cart = get_valid_cart()
    product_key = str(product_id)

    if product_key not in cart:
        flash("Product not found in cart.", "error")
        return redirect(url_for("cart.view_cart"))

    try:
        quantity = int(request.form.get("quantity", 0))

    except (ValueError, TypeError):
        flash("Invalid quantity.", "error")
        return redirect(url_for("cart.view_cart"))

    product = Product.query.filter_by(
        id=product_id,
        is_active=True
    ).first()

    if not product:
        cart.pop(product_key, None)
        session["cart"] = cart
        flash("Product is no longer available.", "error")
        return redirect(url_for("cart.view_cart"))

    if quantity <= 0:
        flash("Quantity must be at least 1.", "error")
        return redirect(url_for("cart.view_cart"))

    if quantity > product.stock_quantity:
        flash("Requested quantity exceeds available stock.", "error")
        return redirect(url_for("cart.view_cart"))

    cart[product_key] = quantity
    session["cart"] = cart

    flash("Cart updated successfully!", "success")

    return redirect(url_for("cart.view_cart"))


@cart_bp.route("/remove/<int:product_id>", methods=["POST"])
def remove_from_cart(product_id):

    cart = get_valid_cart()
    product_key = str(product_id)

    if product_key in cart:
        cart.pop(product_key)
        session["cart"] = cart
        flash("Product removed from cart.", "success")

    return redirect(url_for("cart.view_cart"))
