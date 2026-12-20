from app import app
from extensions import db
from models import Product


products = [
    {
        "name": "Laptop Pro 15",
        "description": "High-performance laptop for work and study.",
        "price": 1299.99,
        "stock_quantity": 15,
        "category": "Laptops",
        "image_url": "/static/images/laptop.jpg"
    },
    {
        "name": "Wireless Mouse",
        "description": "Wireless mouse for everyday use.",
        "price": 29.99,
        "stock_quantity": 49,
        "category": "Accessories",
        "image_url": "/static/images/mouse.jpg"
    },
    {
        "name": "Mechanical Keyboard",
        "description": "Mechanical keyboard with responsive keys.",
        "price": 89.99,
        "stock_quantity": 24,
        "category": "Accessories",
        "image_url": "/static/images/keyboard.jpg"
    },
    {
        "name": "Smart Monitor 27",
        "description": "27-inch monitor for work and entertainment.",
        "price": 349.99,
        "stock_quantity": 12,
        "category": "Monitors",
        "image_url": "/static/images/monitor.jpg"
    },
    {
        "name": "USB-C Hub",
        "description": "Multi-port USB-C connectivity hub.",
        "price": 44.99,
        "stock_quantity": 0,
        "category": "Accessories",
        "image_url": "/static/images/usb-hub.jpg"
    },
    {
        "name": "Office Chair",
        "description": "Comfortable office chair for long working hours.",
        "price": 199.99,
        "stock_quantity": 8,
        "category": "Furniture",
        "image_url": "/static/images/chair.jpg"
    }
]


def seed_products():
    added = 0

    for product_data in products:
        existing = Product.query.filter_by(
            name=product_data["name"]
        ).first()

        if existing is None:
            db.session.add(Product(**product_data))
            added += 1

    db.session.commit()
    print(f"Successfully added {added} products.")


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        seed_products()
