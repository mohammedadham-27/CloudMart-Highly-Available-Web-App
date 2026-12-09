
from functools import wraps
from decimal import Decimal, InvalidOperation

from flask import (
    Blueprint,
    abort,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from flask_login import login_required, current_user
from extensions import db
from models import Order, Product, Inventory


admin_bp = Blueprint(
    "admin",
    __name__,
    url_prefix="/admin"
)


def admin_required(view_function):

    @wraps(view_function)
    @login_required
    def wrapped_view(*args, **kwargs):

        if current_user.role != "admin":
            abort(403)

        return view_function(*args, **kwargs)

    return wrapped_view


@admin_bp.route("/dashboard")
@admin_required
def dashboard():

    total_orders = Order.query.count()
    total_products = Product.query.count()

    pending_orders = Order.query.filter_by(
        status="pending"
    ).count()

    orders = Order.query.order_by(
        Order.created_at.desc()
    ).all()

    return render_template(
        "admin/dashboard.html",
        total_orders=total_orders,
        total_products=total_products,
        pending_orders=pending_orders,
        orders=orders
    )


@admin_bp.route("/orders/<int:order_id>")
@admin_required
def order_details(order_id):

    order = db.session.get(Order, order_id)

    if not order:
        abort(404)

    return render_template(
        "admin/order_details.html",
        order=order
    )





@admin_bp.route("/orders/<int:order_id>/update-status", methods=["POST"])
@admin_required
def update_order_status(order_id):

    order = db.session.get(Order, order_id)

    if not order:
        abort(404)

    allowed_transitions = {
        "pending": ["processing", "cancelled"],
        "processing": ["shipped", "cancelled"],
        "shipped": ["delivered"],
        "delivered": [],
        "cancelled": []
    }

    new_status = request.form.get("status", "").strip()

    if new_status not in allowed_transitions.get(order.status, []):
        flash(
            f"Cannot change order status from {order.status} to {new_status}.",
            "error"
        )
        return redirect(url_for("admin.dashboard"))

    try:

        if new_status == "cancelled":

            for item in order.items:

                product = db.session.get(Product, item.product_id)

                if product:

                    product.stock_quantity += item.quantity

                    inventory_record = Inventory(
                        product_id=product.id,
                        change_quantity=item.quantity,
                        reason=f"Order #{order.id} cancellation"
                    )

                    db.session.add(inventory_record)

        order.status = new_status

        db.session.commit()

    except Exception:

        db.session.rollback()

        flash("Unable to update order status.", "error")
        return redirect(url_for("admin.dashboard"))

    flash(
        f"Order #{order.id} status updated to {new_status}.",
        "success"
    )

    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/products")
@admin_required
def manage_products():

    products = Product.query.order_by(
        Product.id.desc()
    ).all()

    return render_template(
        "admin/products.html",
        products=products
    )



@admin_bp.route("/products/add", methods=["GET", "POST"])
@admin_required
def add_product():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        category = request.form.get("category", "").strip()
        image_url = request.form.get("image_url", "").strip()

        try:
            price = Decimal(request.form.get("price", ""))
            stock_quantity = int(request.form.get("stock_quantity", ""))

        except (InvalidOperation, ValueError):
            flash("Please enter valid price and stock values.", "error")
            return redirect(url_for("admin.add_product"))

        if not name or not description or not category:
            flash("Please complete all required fields.", "error")
            return redirect(url_for("admin.add_product"))

        if price <= 0 or stock_quantity < 0:
            flash("Price must be positive and stock cannot be negative.", "error")
            return redirect(url_for("admin.add_product"))

        if len(name) > 150 or len(category) > 80:
            flash("Product name or category is too long.", "error")
            return redirect(url_for("admin.add_product"))

        new_product = Product(
            name=name,
            description=description,
            category=category,
            price=price,
            stock_quantity=stock_quantity,
            image_url=image_url or None,
            is_active=True
        )

        try:
            db.session.add(new_product)
            db.session.flush()

            if stock_quantity > 0:

                inventory_record = Inventory(
                    product_id=new_product.id,
                    change_quantity=stock_quantity,
                    reason="Initial stock"
                )

                db.session.add(inventory_record)

            db.session.commit()

        except Exception:
            db.session.rollback()
            flash("Unable to add product. Please try again.", "error")
            return redirect(url_for("admin.add_product"))

        flash("Product added successfully!", "success")

        return redirect(url_for("admin.manage_products"))

    return render_template("admin/add_product.html")




@admin_bp.route("/products/<int:product_id>/edit", methods=["GET", "POST"])
@admin_required
def edit_product(product_id):

    product = db.session.get(Product, product_id)

    if not product:
        abort(404)

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        category = request.form.get("category", "").strip()
        image_url = request.form.get("image_url", "").strip()

        try:
            price = Decimal(request.form.get("price", ""))

        except InvalidOperation:
            flash("Please enter a valid price.", "error")
            return redirect(
                url_for("admin.edit_product", product_id=product.id)
            )

        if not name or not description or not category:
            flash("Please complete all required fields.", "error")
            return redirect(
                url_for("admin.edit_product", product_id=product.id)
            )

        if price <= 0:
            flash("Price must be positive.", "error")
            return redirect(
                url_for("admin.edit_product", product_id=product.id)
            )

        if len(name) > 150 or len(category) > 80:
            flash("Product name or category is too long.", "error")
            return redirect(
                url_for("admin.edit_product", product_id=product.id)
            )

        product.name = name
        product.description = description
        product.category = category
        product.price = price
        product.image_url = image_url or None

        try:
            db.session.commit()

        except Exception:
            db.session.rollback()
            flash("Unable to update product. Please try again.", "error")
            return redirect(
                url_for("admin.edit_product", product_id=product.id)
            )

        flash("Product updated successfully!", "success")

        return redirect(url_for("admin.manage_products"))

    return render_template(
        "admin/edit_product.html",
        product=product
    )



@admin_bp.route("/products/<int:product_id>/toggle-status", methods=["POST"])
@admin_required
def toggle_product_status(product_id):

    product = db.session.get(Product, product_id)

    if not product:
        abort(404)

    product.is_active = not product.is_active

    db.session.commit()

    if product.is_active:
        flash("Product activated successfully!", "success")
    else:
        flash("Product deactivated successfully!", "success")

    return redirect(url_for("admin.manage_products"))


@admin_bp.route("/products/<int:product_id>/inventory", methods=["GET", "POST"])
@admin_required
def update_inventory(product_id):

    product = db.session.get(Product, product_id)

    if not product:
        abort(404)

    if request.method == "POST":

        try:
            change_quantity = int(
                request.form.get("change_quantity", "")
            )

        except ValueError:
            flash("Please enter a valid quantity.", "error")
            return redirect(
                url_for("admin.update_inventory", product_id=product.id)
            )

        reason = request.form.get("reason", "").strip()

        if change_quantity == 0:
            flash("Quantity change cannot be zero.", "error")
            return redirect(
                url_for("admin.update_inventory", product_id=product.id)
            )

        if not reason:
            flash("Please provide a reason for the change.", "error")
            return redirect(
                url_for("admin.update_inventory", product_id=product.id)
            )

        if len(reason) > 100:
            flash("Reason cannot exceed 100 characters.", "error")
            return redirect(
                url_for("admin.update_inventory", product_id=product.id)
            )

        new_quantity = product.stock_quantity + change_quantity

        if new_quantity < 0:
            flash("Insufficient stock for this adjustment.", "error")
            return redirect(
                url_for("admin.update_inventory", product_id=product.id)
            )

        try:
            product.stock_quantity = new_quantity

            inventory_record = Inventory(
                product_id=product.id,
                change_quantity=change_quantity,
                reason=reason
            )

            db.session.add(inventory_record)
            db.session.commit()

        except Exception:
            db.session.rollback()
            flash("Unable to update inventory.", "error")
            return redirect(
                url_for("admin.update_inventory", product_id=product.id)
            )

        flash("Inventory updated successfully!", "success")

        return redirect(url_for("admin.manage_products"))

    return render_template(
        "admin/inventory.html",
        product=product
    )

@admin_bp.route("/inventory/history")
@admin_required
def inventory_history():

    inventory_records = Inventory.query.order_by(
        Inventory.created_at.desc()
    ).all()

    return render_template(
        "admin/inventory_history.html",
        inventory_records=inventory_records
    )
