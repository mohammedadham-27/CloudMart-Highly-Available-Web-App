import os

from flask import Flask, render_template

from config import DevelopmentConfig, ProductionConfig
from extensions import db, login_manager, migrate, csrf
from models import User, Product

from routes.auth import auth_bp
from routes.orders import orders_bp
from routes.products import products_bp
from routes.cart import cart_bp
from routes.admin import admin_bp


def create_app(config_class=None):

    app = Flask(__name__)

    if config_class is None:
        environment = os.getenv("FLASK_ENV", "development").lower()

        if environment == "production":
            config_class = ProductionConfig
        else:
            config_class = DevelopmentConfig

    app.config.from_object(config_class)

    if not app.config.get("SECRET_KEY"):
        raise RuntimeError(
            "SECRET_KEY must be configured before starting the application."
        )

    db.init_app(app)

    login_manager.init_app(app)
    login_manager.login_view = "auth.login"

    migrate.init_app(app, db)
    csrf.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):

        try:
            return db.session.get(User, int(user_id))
        except (ValueError, TypeError):
            return None

    app.register_blueprint(auth_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(admin_bp)

    @app.route("/")
    def home():

        featured_products = Product.query.filter_by(
            is_active=True
        ).order_by(
            Product.id.desc()
        ).limit(4).all()

        categories = db.session.query(
            Product.category
        ).filter_by(
            is_active=True
        ).distinct().limit(4).all()

        return render_template(
            "index.html",
            featured_products=featured_products,
            categories=[category[0] for category in categories]
        )

    return app


app = create_app()


if __name__ == "__main__":

    app.run(
        host="127.0.0.1" if app.debug else "0.0.0.0",
        port=int(os.getenv("PORT", 5000)),
        debug=app.debug
    )
