# Import Flask to create the web app and Response to send content to the browser.
from flask import Flask, Response, abort, redirect, render_template, request, url_for, flash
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
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/menu")
def menu():
    items = db.get_db().execute(
        "SELECT id, name, category, price_cents, available "
        "FROM menu_items ORDER BY id"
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


@app.route("/order/new")
def new_order():
    items = db.get_db().execute(
        "SELECT id, name, price_cents, available FROM menu_items ORDER BY id"
    ).fetchall()
    return render_template("order.html", items=items)

@app.route("/kitchen")
def kitchen():
    return render_template("kitchen.html", orders=KITCHEN_ORDERS)


@app.route("/orders")
def order_history():
    return render_template("orders.html", orders=COMPLETED_ORDERS)

@app.route("/admin/menu/new", methods=["GET", "POST"])
def admin_menu_new():
    if request.method == "GET":
        return render_template("admin_menu_new.html")

    name = request.form.get("name", "").strip()
    category = request.form.get("category", "").strip()
    price = request.form.get("price", "").strip()

    if not name or not category:
        return render_template(
            "admin_menu_new.html", error="Enter an item name and category."
        ), 400

    if not re.fullmatch(r"[0-9]{1,9}(?:\.[0-9]{1,2})?", price):
        return render_template(
            "admin_menu_new.html", error="Enter a price like 3.50."
        ), 400

    dollars, _, cents = price.partition(".")
    price_cents = int(dollars) * 100 + int(cents.ljust(2, "0"))

    connection = db.get_db()
    connection.execute(
        """
        INSERT INTO menu_items (name, category, price_cents, available)
        VALUES (?, ?, ?, ?)
        """,
        (name, category, price_cents, 1),
    )
    connection.commit()
    return redirect(url_for("menu"))

@app.route("/items/<int:item_id>/edit", methods=["GET", "POST"])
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
    name = values["name"].strip()
    category = values["category"].strip()
    price = values["price"].strip()

    if not name or not category:
        return render_template(
            "edit_item.html", item=item, values=values,
            error="Enter an item name and category.",
        ), 400

    if not re.fullmatch(r"[0-9]{1,9}(?:\.[0-9]{1,2})?", price):
        return render_template(
            "edit_item.html", item=item, values=values,
            error="Enter a price like 3.50.",
        ), 400

    dollars, _, cents = price.partition(".")
    price_cents = int(dollars) * 100 + int(cents.ljust(2, "0"))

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