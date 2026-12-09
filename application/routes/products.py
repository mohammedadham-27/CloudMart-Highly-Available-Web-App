
from flask import Blueprint, render_template, request
from models import Product


products_bp = Blueprint(
    "products",
    __name__,
    url_prefix="/products"
)


@products_bp.route("/")
def product_list():

    search_query = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()

    query = Product.query.filter_by(is_active=True)

    if search_query:
        query = query.filter(
            Product.name.ilike(f"%{search_query}%")
        )

    if category:
        query = query.filter_by(category=category)

    products = query.order_by(
        Product.name.asc()
    ).all()

    categories = [
        row[0]
        for row in Product.query.with_entities(
            Product.category
        ).filter(
            Product.is_active.is_(True),
            Product.stock_quantity > 0
        ).distinct().order_by(
            Product.category
        ).all()
    ]

    return render_template(
        "products/list.html",
        products=products,
        categories=categories,
        search_query=search_query,
        selected_category=category
    )


@products_bp.route("/<int:product_id>")
def product_detail(product_id):

    product = Product.query.filter_by(
        id=product_id,
        is_active=True
    ).first_or_404()

    return render_template(
        "products/detail.html",
        product=product
    )
