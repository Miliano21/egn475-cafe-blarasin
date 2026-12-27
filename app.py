from functools import wraps
from flask import g

from sqlite3 import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash
from flask import Flask, Response, abort, redirect, render_template, request, url_for, flash, session
from pathlib import Path
import re
import db
import os
# Create the Flask app using the name of the current Python module.
app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
instance_dir = Path(app.instance_path)
instance_dir.mkdir(parents=True, exist_ok=True)
app.config["DATABASE"] = instance_dir / "cafe.sqlite"
db.init_app(app)
@app.before_request
def load_logged_in_user():
    g.user = None
    user_id = session.get("user_id")
    if user_id is not None:
        g.user = db.get_db().execute(
            "SELECT id, username, role FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if g.user is None:
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped_view


def staff_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if g.user is None or g.user["role"] != "staff":
            abort(403)
        return view(*args, **kwargs)

    return wrapped_view


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html", username="")

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    if not username:
        return render_template(
            "register.html", username=username, error="Enter a username."
        ), 400

    if len(password) < 8 or not password.strip():
        return render_template(
            "register.html",
            username=username,
            error="Use at least 8 characters for your password.",
        ), 400

    connection = db.get_db()
    try:
        with connection:
            connection.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                (username, generate_password_hash(password), "customer"),
            )
    except IntegrityError:
        return render_template(
            "register.html", username=username, error="That username is taken."
        ), 400

    flash("Account created.")
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html", username="")

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    user = db.get_db().execute(
        "SELECT id, password_hash FROM users WHERE username = ?",
        (username,),
    ).fetchone()

    if user is None or not check_password_hash(user["password_hash"], password):
        return render_template(
            "login.html", username=username, error="Invalid username or password."
        ), 400

    session.clear()
    session["user_id"] = user["id"]
    flash("You’re logged in.")
    return redirect(url_for("home"))


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))



KITCHEN_ORDERS = [
    {
        "id": 1042,
        "time": "12:05 PM",
        "items": ["1 Cuban sandwich", "1 café con leche"],
        "status": "Ready",
    },
    {
        "id": 1043,
        "time": "12:06 PM",
        "items": ["2 guava pastelitos"],
        "status": "Preparing",
    },
    {
        "id": 1044,
        "time": "12:08 PM",
        "items": ["1 Cuban sandwich"],
        "status": "Received",
    },
]
COMPLETED_ORDERS = [
    {
        "id": 1041,
        "time": "12:02 PM",
        "items": ["1 Medianoche sandwich", "1 cortadito"],
        "total_cents": 1045,
        "status": "Picked Up",
    },
    {
        "id": 1040,
        "time": "11:57 AM",
        "items": ["1 Cuban sandwich"],
        "total_cents": 850,
        "status": "Picked Up",
    },
    {
        "id": 1039,
        "time": "11:49 AM",
        "items": ["2 guava pastelitos", "1 café con leche"],
        "total_cents": 900,
        "status": "Picked Up",
    },
]
@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/menu")
def menu():
    show_unavailable = g.user is not None and g.user["role"] == "staff"
    items = db.get_db().execute(
        "SELECT id, name, category, price_cents, available "
        "FROM menu_items WHERE available = 1 OR ? ORDER BY id",
        (show_unavailable,),
    ).fetchall()
    return render_template("menu.html", items=items)


@app.route("/menu/<int:item_id>")
def item_detail(item_id):
    item = db.get_db().execute(
        "SELECT id, name, category, price_cents, available "
        "FROM menu_items WHERE id = ?",
        (item_id,),
    ).fetchone()

    if item is None:
        abort(404)

    return render_template("item.html", item=item)


@app.route("/order/new", methods=["GET", "POST"])
@login_required
def new_order():
    connection = db.get_db()
    errors = []

    with connection:
        if request.method == "POST":
            connection.execute("BEGIN IMMEDIATE")

        items = connection.execute(
            "SELECT id, name, price_cents, available FROM menu_items ORDER BY id"
        ).fetchall()

        if request.method == "POST":
            customer_name = request.form.get("customer_name", "").strip()
            item_id = request.form.get("item", type=int)
            quantity = request.form.get("quantity", type=int)

            if not customer_name:
                errors.append("Enter your name.")
            elif len(customer_name) > 80:
                errors.append("Use 80 characters or fewer for the pickup name.")
            if not any(item["id"] == item_id and item["available"] for item in items):
                errors.append("Choose an available menu item.")
            if quantity is None or not 1 <= quantity <= 20:
                errors.append("Enter a whole-number quantity from 1 to 20.")

            if not errors:
                order = connection.execute(
                                   "INSERT INTO orders (user_id, customer_name) VALUES (?, ?)",
                    (g.user["id"], customer_name),
                )
                order_id = order.lastrowid
                connection.execute(
                    "INSERT INTO order_items (order_id, menu_item_id, quantity) "
                    "VALUES (?, ?, ?)",
                    (order_id, item_id, quantity),
                )

    if errors:
        return render_template("order.html", items=items, errors=errors), 400
    if request.method == "POST":
        selected_item = next(item for item in items if item["id"] == item_id)
        session["pickup_confirmation"] = {
            "order_id": order_id,
            "customer_name": customer_name,
            "item_name": selected_item["name"],
            "quantity": quantity,
            "total_cents": selected_item["price_cents"] * quantity,
        }
        return redirect(url_for("order_confirmation"))
    return render_template("order.html", items=items)


@app.route("/order/confirmation")
@login_required
def order_confirmation():
    confirmation = session.get("pickup_confirmation")
    if confirmation is None:
        return redirect(url_for("new_order"))
    return render_template("order_confirmation.html", confirmation=confirmation)


NEXT_STATUS = {
    "received": "preparing",
    "preparing": "ready",
    "ready": "picked up",
}




@app.route("/kitchen")
@login_required
@staff_required
def kitchen():
    connection = db.get_db()
    orders = connection.execute(
        "SELECT id, customer_name, status FROM orders "
        "ORDER BY CASE WHEN lower(status) = 'preparing' THEN 0 ELSE 1 END, id"
    ).fetchall()
    items = connection.execute(
        "SELECT order_items.order_id, menu_items.name, order_items.quantity "
        "FROM order_items "
        "JOIN menu_items ON menu_items.id = order_items.menu_item_id "
        "ORDER BY order_items.id"
    ).fetchall()

    items_by_order = {}
    for item in items:
        items_by_order.setdefault(item["order_id"], []).append(item)

    return render_template(
        "kitchen.html",
        orders=orders,
        items_by_order=items_by_order,
        next_status=NEXT_STATUS,
    )

@app.route("/orders/<int:order_id>/status", methods=["POST"])
@login_required
@staff_required
def update_order_status(order_id):
    connection = db.get_db()
    order = connection.execute(
        "SELECT status FROM orders WHERE id = ?", (order_id,)
    ).fetchone()

    if order is None:
        abort(404)

    current_status = order["status"]
    requested_status = request.form.get("status")
    if not requested_status or NEXT_STATUS.get(current_status) != requested_status:
        flash("That status change is no longer available.")
        return redirect(url_for("kitchen"))

    updated = connection.execute(
        "UPDATE orders SET status = ? WHERE id = ? AND status = ?",
        (requested_status, order_id, current_status),
    )
    connection.commit()

    if updated.rowcount:
        flash(f"Order #{order_id} moved to {requested_status}.")
    else:
        flash("That status change is no longer available.")

    return redirect(url_for("kitchen"))

@app.route("/orders")
@login_required
def order_history():
    orders = db.get_db().execute(
        "SELECT id, customer_name, status "
        "FROM orders WHERE user_id = ? ORDER BY id DESC",
        (g.user["id"],),
    ).fetchall()
    return render_template("orders.html", orders=orders)

MENU_CATEGORIES = ("Bakery", "Drinks", "Sandwiches", "Sides")


def validate_menu_item(form):
    name = form.get("name", "").strip()
    category = form.get("category", "").strip()
    price = form.get("price", "").strip()
    errors = []
    price_cents = None

    if not name:
        errors.append("Enter an item name.")
    elif len(name) > 80:
        errors.append("Use 80 characters or fewer for the item name.")

    if category not in MENU_CATEGORIES:
        errors.append("Choose Bakery, Drinks, Sandwiches, or Sides.")

    if re.fullmatch(r"[0-9]{1,9}(?:\.[0-9]{1,2})?", price):
        dollars, _, cents = price.partition(".")
        price_cents = int(dollars) * 100 + int(cents.ljust(2, "0"))

    if price_cents is None or not 1 <= price_cents <= 5000:
        errors.append("Enter a price from $0.01 to $50.00 with up to two decimal places.")

    return name, category, price_cents, errors
@app.route("/admin/menu/new", methods=["GET", "POST"])
@login_required
@staff_required
def admin_menu_new():
    if request.method == "GET":
        return render_template("admin_menu_new.html", categories=MENU_CATEGORIES)

    name, category, price_cents, errors = validate_menu_item(request.form)
    if errors:
        return render_template("admin_menu_new.html", categories=MENU_CATEGORIES, errors=errors), 400

    connection = db.get_db()
    connection.execute(
        """
        INSERT INTO menu_items (name, category, price_cents, available)
        VALUES (?, ?, ?, ?)
        """,
        (name, category, price_cents, 1),
    )
    connection.commit()
    flash("Menu item added successfully.")
    return redirect(url_for("menu"))

@app.route("/items/<int:item_id>/edit", methods=["GET", "POST"])
@login_required
@staff_required
def edit_item(item_id):
    connection = db.get_db()
    item = connection.execute(
        "SELECT id, name, category, price_cents "
        "FROM menu_items WHERE id = ?",
        (item_id,),
    ).fetchone()

    if item is None:
        abort(404)

    if request.method == "GET":
        values = {
            "name": item["name"],
            "category": item["category"],
            "price": f'{item["price_cents"] // 100}.{item["price_cents"] % 100:02d}',
        }
        return render_template("edit_item.html", item=item, values=values)

    values = {
        "name": request.form.get("name", ""),
        "category": request.form.get("category", ""),
        "price": request.form.get("price", ""),
    }
    name, category, price_cents, errors = validate_menu_item(values)
    if errors:
        return render_template(
            "edit_item.html", item=item, values=values, errors=errors
        ), 400
    result = connection.execute(
        "UPDATE menu_items SET name = ?, category = ?, price_cents = ? "
        "WHERE id = ?",
        (name, category, price_cents, item_id),
    )
    if result.rowcount == 0:
        abort(404)

    connection.commit()
    flash("Menu item updated successfully.")
    return redirect(url_for("menu"))

@app.route("/items/<int:item_id>/delete", methods=["POST"])
@login_required
@staff_required
def delete_item(item_id):
    connection = db.get_db()
    deleted = connection.execute(
        """
        DELETE FROM menu_items
        WHERE id = ?
          AND NOT EXISTS (SELECT 1 FROM order_items WHERE menu_item_id = ?)
        """,
        (item_id, item_id),
    )

    if deleted.rowcount:
        message = "Menu item deleted."
    else:
        updated = connection.execute(
            "UPDATE menu_items SET available = 0 WHERE id = ?",
            (item_id,),
        )
        if not updated.rowcount:
            abort(404)
        message = "This item is in an order and was marked unavailable."

    connection.commit()
    flash(message)
    return redirect(url_for("menu"))