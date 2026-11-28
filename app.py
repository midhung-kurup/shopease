
from flask import Flask, render_template, redirect, url_for, session, request
from database import init_db, get_db
import os

app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "shopease-local-development-key"
)

PRODUCTS = [
    {"id": 1, "name": "Wireless Headphones", "price": 2499, "category": "Audio", "image": "headphones.jpg"},
    {"id": 2, "name": "Mechanical Keyboard", "price": 3499, "category": "Accessories", "image": "keyboard.jpg"},
    {"id": 3, "name": "Smart Watch", "price": 4999, "category": "Wearables", "image": "watch.jpg"},
    {"id": 4, "name": "Gaming Mouse", "price": 1499, "category": "Accessories", "image": "mouse.jpg"},
    {"id": 5, "name": "Bluetooth Speaker", "price": 1999, "category": "Audio", "image": "speaker.jpg"},
    {"id": 6, "name": "Laptop Stand", "price": 1299, "category": "Accessories", "image": "stand.jpg"}
]


@app.route("/")
def home():
    return render_template("index.html", products=PRODUCTS)


@app.route("/product/<int:product_id>")
def product_details(product_id):
    product = next(
        (p for p in PRODUCTS if p["id"] == product_id),
        None
    )

    if product is None:
        return "Product not found", 404

    return render_template("product.html", product=product)


@app.route("/add-to-cart/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    product = next(
        (p for p in PRODUCTS if p["id"] == product_id),
        None
    )

    if product is None:
        return "Product not found", 404

    cart = session.get("cart", {})
    key = str(product_id)
    cart[key] = cart.get(key, 0) + 1
    session["cart"] = cart

    return redirect(url_for("view_cart"))


@app.route("/cart")
def view_cart():
    cart = session.get("cart", {})
    cart_items = []
    total = 0

    for product in PRODUCTS:
        quantity = cart.get(str(product["id"]), 0)

        if quantity > 0:
            item = product.copy()
            item["quantity"] = quantity
            item["subtotal"] = product["price"] * quantity
            total += item["subtotal"]
            cart_items.append(item)

    return render_template(
        "cart.html",
        cart_items=cart_items,
        total=total
    )


@app.route("/update-cart/<int:product_id>", methods=["POST"])
def update_cart(product_id):
    quantity = request.form.get("quantity", type=int)
    cart = session.get("cart", {})
    key = str(product_id)

    if not any(p["id"] == product_id for p in PRODUCTS):
        return "Product not found", 404

    if quantity is None or quantity < 1:
        cart.pop(key, None)
    else:
        cart[key] = min(quantity, 10)

    session["cart"] = cart
    return redirect(url_for("view_cart"))


@app.route("/checkout", methods=["POST"])
def checkout():
    cart = session.get("cart", {})

    if not cart:
        return redirect(url_for("view_cart"))

    total = sum(
        p["price"] * cart.get(str(p["id"]), 0)
        for p in PRODUCTS
    )

    db = get_db()
    cursor = db.execute(
        "INSERT INTO orders (total) VALUES (?)",
        (total,)
    )
    order_id = cursor.lastrowid
    db.commit()
    db.close()

    session["cart"] = {}

    return render_template(
        "order_success.html",
        order_id=order_id,
        total=total
    )


@app.context_processor
def cart_count():
    cart = session.get("cart", {})
    return {"cart_count": sum(cart.values())}


if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=6003, debug=False)

