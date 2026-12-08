# Import Flask to create the web app and Response to send content to the browser.
from flask import Flask, Response, abort, render_template

# Create the Flask app using the name of the current Python module.
app = Flask(__name__)
MENU_ITEMS = [
    {"id": 1, "name": "Cuban sandwich", "category": "Sandwiches", "price_cents": 850, "available": True},
    {"id": 2, "name": "Café con leche", "category": "Drinks", "price_cents": 350, "available": True},
    {"id": 3, "name": "Guava pastelito", "category": "Bakery", "price_cents": 275, "available": True},
    {"id": 4, "name": "Croquetas", "category": "Sides", "price_cents": 400, "available": False},
    {"id": 5, "name": "Medianoche sandwich", "category": "Sandwiches", "price_cents": 795, "available": True},
    {"id": 6, "name": "Cortadito", "category": "Drinks", "price_cents": 250, "available": True},
]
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
# Connect the home page URL to the function below.
@app.route("/")
# Define the function that handles requests to the home page.
def home():
    # Send the welcome message to the browser as plain text.
     return render_template("index.html")


# Connect the /about URL to the function below.
@app.route("/about")
# Define the function that handles requests to the About page.
def about():
    # Build and return the response for the About page.
    return Response(
        # Set the sentence visitors will see on the page.
        "Kofi Café serves fresh coffee and pastries.",
        # Tell the browser that the response is plain text.
        mimetype="text/plain",
    # Close the Response call.
    )
@app.route("/menu")
def menu():
    return render_template("menu.html", items=MENU_ITEMS)
@app.route("/menu/<int:item_id>")
def item_detail(item_id):
    item = next((item for item in MENU_ITEMS if item["id"] == item_id), None)
    if item is None:
        abort(404)
    return render_template("item.html", item=item)

@app.route("/order/new")
def new_order():
    return render_template("order.html", items=MENU_ITEMS)

@app.route("/kitchen")
def kitchen():
    return render_template("kitchen.html", orders=KITCHEN_ORDERS)

@app.route("/orders")
def order_history():
    return render_template("orders.html", orders=COMPLETED_ORDERS)