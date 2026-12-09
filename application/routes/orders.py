
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

from flask_login import login_required, current_user
from sqlalchemy import update
from extensions import db
from models import Order, OrderItem, Product, Inventory
from decimal import Decimal


orders_bp = Blueprint(
    "orders",
    __name__,
    url_prefix="/orders"
)


@orders_bp.route("/my-orders")
@login_required
def my_orders():

    if current_user.role == "admin":
        orders = Order.query.order_by(
            Order.created_at.desc()
        ).all()
    else:
        orders = Order.query.filter_by(
            user_id=current_user.id
        ).order_by(
            Order.created_at.desc()
        ).all()

    return render_template(
        "orders/my_orders.html",
        orders=orders
    )


@orders_bp.route("/my-orders/<int:order_id>")
@login_required
def my_order_details(order_id):

    query = Order.query.filter_by(id=order_id)

    if current_user.role != "admin":
        query = query.filter_by(user_id=current_user.id)

    order = query.first_or_404()

    return render_template(
        "orders/order_details.html",
        order=order
    )


@orders_bp.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():

    cart = session.get("cart", {})

    if not isinstance(cart, dict):
        session["cart"] = {}
        flash("Invalid cart data. Your cart has been cleared.", "error")
        return redirect(url_for("cart.view_cart"))

    if not cart:
        flash("Your shopping cart is empty.", "error")
        return redirect(url_for("cart.view_cart"))

    cart_items = []
    total = Decimal("0.00")

    for product_id, quantity in cart.items():

        try:
            product_id = int(product_id)
            quantity = int(quantity)

        except (ValueError, TypeError):
            flash("Invalid cart data.", "error")
            return redirect(url_for("cart.view_cart"))

        product = Product.query.filter_by(
            id=product_id,
            is_active=True
        ).first()

        if not product or quantity <= 0:
            flash("A product in your cart is unavailable.", "error")
            return redirect(url_for("cart.view_cart"))

        if quantity > product.stock_quantity:
            flash(
                f"Not enough stock for {product.name}.",
                "error"
            )
            return redirect(url_for("cart.view_cart"))

        subtotal = product.price * quantity
        total += subtotal

        cart_items.append({
            "product": product,
            "quantity": quantity,
            "subtotal": subtotal
        })

    if request.method == "POST":

        try:

            order = Order(
                user_id=current_user.id,
                total_amount=total,
                status="pending"
            )

            db.session.add(order)
            db.session.flush()

            for item in cart_items:

                product = item["product"]
                quantity = item["quantity"]

                stock_update = db.session.execute(
                    update(Product)
                    .where(
                        Product.id == product.id,
                        Product.is_active.is_(True),
                        Product.stock_quantity >= quantity
                    )
                    .values(
                        stock_quantity=Product.stock_quantity - quantity
                    )
                )

                if stock_update.rowcount != 1:
                    raise ValueError(
                        f"Not enough stock for {product.name}."
                    )

                order_item = OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    quantity=quantity,
                    unit_price=product.price
                )

                inventory_record = Inventory(
                    product_id=product.id,
                    change_quantity=-quantity,
                    reason=f"Order #{order.id}"
                )

                db.session.add(order_item)
                db.session.add(inventory_record)

            db.session.commit()

            session.pop("cart", None)

            flash(
                "Your order has been placed successfully!",
                "success"
            )

            return redirect(url_for("orders.my_orders"))

        except Exception:
            db.session.rollback()

            flash(
                "Unable to place your order. Please check your cart and try again.",
                "error"
            )

            return redirect(url_for("cart.view_cart"))

    return render_template(
        "orders/checkout.html",
        cart_items=cart_items,
        total=total
    )
