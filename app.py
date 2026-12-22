from flask import Flask, render_template, request, redirect, url_for, session, flash
from datetime import datetime
import uuid

app = Flask(__name__)
app.secret_key = "shopease_secret_key_2026"

# Product details
# Keep these IDs consistent across the project.
products = {
    1: {
        "id": 1,
        "name": "Wireless Headphones",
        "price": 1499
    },
    2: {
        "id": 2,
        "name": "Smart Watch",
        "price": 2499
    },
    3: {
        "id": 3,
        "name": "Running Shoes",
        "price": 1999
    },
    4: {
        "id": 4,
        "name": "Laptop Bag",
        "price": 999
    }
}


def get_cart_items():
    cart = session.get("cart", {})
    cart_items = []
    total = 0

    for product_id, quantity in cart.items():
        try:
            product_id = int(product_id)
            quantity = int(quantity)
        except (ValueError, TypeError):
            continue

        product = products.get(product_id)

        if product and quantity > 0:
            subtotal = product["price"] * quantity

            cart_items.append({
                "id": product_id,
                "name": product["name"],
                "price": product["price"],
                "quantity": quantity,
                "subtotal": subtotal
            })

            total += subtotal

    return cart_items, total


# Homepage
@app.route("/")
def home():
    return render_template("index.html", products=products)


# Add product to cart
@app.route("/add_to_cart/<int:product_id>", methods=["POST", "GET"])
def add_to_cart(product_id):
    if product_id not in products:
        flash("Product not found.")
        return redirect(url_for("home"))

    cart = session.get("cart", {})
    key = str(product_id)

    cart[key] = int(cart.get(key, 0)) + 1

    session["cart"] = cart
    session.modified = True

    return redirect(url_for("view_cart"))


# Shopping cart
@app.route("/cart")
def view_cart():
    cart_items, total = get_cart_items()

    return render_template(
        "cart.html",
        cart_items=cart_items,
        total=total
    )


# Increase or decrease quantity
@app.route("/update_quantity/<int:product_id>/<action>", methods=["POST"])
def update_quantity(product_id, action):
    cart = session.get("cart", {})
    key = str(product_id)

    if key in cart:
        if action == "increase":
            cart[key] = int(cart[key]) + 1

        elif action == "decrease":
            cart[key] = int(cart[key]) - 1

            if cart[key] <= 0:
                cart.pop(key)

    session["cart"] = cart
    session.modified = True

    return redirect(url_for("view_cart"))


# Remove one product
@app.route("/remove_from_cart/<int:product_id>", methods=["POST"])
def remove_from_cart(product_id):
    cart = session.get("cart", {})
    cart.pop(str(product_id), None)

    session["cart"] = cart
    session.modified = True

    return redirect(url_for("view_cart"))


# Clear entire cart
@app.route("/clear_cart", methods=["POST"])
def clear_cart():
    session["cart"] = {}
    session.modified = True

    return redirect(url_for("view_cart"))


# Checkout page
@app.route("/checkout")
def checkout():
    cart_items, total = get_cart_items()

    if not cart_items:
        flash("Your cart is empty.")
        return redirect(url_for("home"))

    return render_template(
        "checkout.html",
        cart_items=cart_items,
        total=total
    )


# Place order (demo only - no payment processing)
@app.route("/place_order", methods=["POST"])
def place_order():
    cart_items, total = get_cart_items()

    if not cart_items:
        flash("Your cart is empty.")
        return redirect(url_for("home"))

    name = request.form.get("name", "").strip()
    mobile = request.form.get("mobile", "").strip()
    email = request.form.get("email", "").strip()
    address = request.form.get("address", "").strip()

    if not all([name, mobile, email, address]):
        flash("Please fill in all customer details.")
        return redirect(url_for("checkout"))

    if not mobile.isdigit() or len(mobile) != 10:
        flash("Enter a valid 10-digit mobile number.")
        return redirect(url_for("checkout"))

    order = {
        "id": str(uuid.uuid4())[:8].upper(),
        "name": name,
        "mobile": mobile,
        "email": email,
        "address": address,
        "items": cart_items,
        "total": total,
        "date": datetime.now().strftime("%d-%m-%Y %H:%M")
    }

    session["last_order"] = order
    session["cart"] = {}
    session.modified = True

    return redirect(url_for("success"))


# Order confirmation page
@app.route("/success")
def success():
    order = session.get("last_order")

    if not order:
        return redirect(url_for("home"))

    return render_template("success.html", order=order)


if __name__ == "__main__":
    app.run(debug=True)