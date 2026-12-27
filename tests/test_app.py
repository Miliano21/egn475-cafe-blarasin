from db import get_db

def test_home_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200

    from db import get_db


def test_menu_page_shows_seeded_item(client):
    response = client.get("/menu")

    assert response.status_code == 200
    assert b"Cuban sandwich" in response.data


def test_customer_pickup_order_is_saved(client, app, login):
    login("test_customer")

    response = client.post(
        "/order/new",
        data={
            "customer_name": "Pickup Customer",
            "item": "1",
            "quantity": "2",
        },
    )

    assert response.status_code == 302

    with app.app_context():
        connection = get_db()
        order = connection.execute(
            "SELECT orders.id, orders.customer_name, orders.user_id, users.username "
            "FROM orders "
            "JOIN users ON users.id = orders.user_id "
            "WHERE orders.customer_name = ?",
            ("Pickup Customer",),
        ).fetchone()

        assert order is not None
        assert order["username"] == "test_customer"

        line_item = connection.execute(
            "SELECT menu_item_id, quantity "
            "FROM order_items WHERE order_id = ?",
            (order["id"],),
        ).fetchone()

        assert line_item is not None
        assert line_item["menu_item_id"] == 1
        assert line_item["quantity"] == 2


def test_successful_order_redirects_to_confirmation(client, login):
    login("test_customer")

    response = client.post(
        "/order/new",
        data={
            "customer_name": "Redirect Customer",
            "item": "2",
            "quantity": "1",
        },
    )

    assert response.status_code == 302
    assert response.headers["Location"] == "/order/confirmation"


def test_staff_can_open_kitchen_board(client, login):
    login("test_staff")

    response = client.get("/kitchen")

    assert response.status_code == 200
    assert b"<h1>Kitchen Board</h1>" in response.data

# EDGE CASE (ChatGPT-assisted): A spaces-only name leaves staff with no pickup name.
def test_blank_pickup_name_rejected(client, login):
    login("test_customer")

    response = client.post(
        "/order/new",
        data={"customer_name": "   ", "item": "1", "quantity": "2"},
    )

    assert response.status_code == 400
    assert b"Enter your name." in response.data


# EDGE CASE (ChatGPT-assisted): An order must include at least one item.
def test_zero_quantity_rejected(client, login):
    login("test_customer")

    response = client.post(
        "/order/new",
        data={"customer_name": "Zero Quantity", "item": "1", "quantity": "0"},
    )

    assert response.status_code == 400
    assert b"Enter a whole-number quantity from 1 to 20." in response.data


# EDGE CASE (ChatGPT-assisted): A sold-out menu item cannot be ordered.
def test_sold_out_item_rejected(client, login):
    login("test_customer")

    response = client.post(
        "/order/new",
        data={"customer_name": "Sold Out", "item": "4", "quantity": "1"},
    )

    assert response.status_code == 400
    assert b"Choose an available menu item." in response.data


# EDGE CASE (ChatGPT-assisted): The Kitchen Board is restricted to staff.
def test_customer_cannot_open_kitchen(client, login):
    login("test_customer")

    response = client.get("/kitchen")

    assert response.status_code == 403

def test_registration_rejects_spaces_only_password(client):
    response = client.post(
        "/register", data={"username": "space_password", "password": " " * 8}
    )
    assert response.status_code == 400
    assert b"Use at least 8 characters for your password." in response.data


def test_pickup_name_over_80_characters_is_rejected(client, login):
    assert login("test_customer").status_code == 302
    response = client.post(
        "/order/new",
        data={"customer_name": "A" * 500, "item": "6", "quantity": "1"},
    )
    assert response.status_code == 400
    assert b"Use 80 characters or fewer for the pickup name." in response.data


def test_add_menu_item_offers_valid_categories(client, login):
    assert login("test_staff").status_code == 302
    response = client.get("/admin/menu/new")
    assert response.status_code == 200
    assert b'<select id="category"' in response.data
    for category in (b"Bakery", b"Drinks", b"Sandwiches", b"Sides"):
        assert b'value="' + category + b'"' in response.data

def test_menu_hides_unavailable_items_from_customers(client, login):
    assert b"Croquetas" not in client.get("/menu").data

    login("test_customer")
    assert b"Croquetas" not in client.get("/menu").data
    client.post("/logout")

    login("test_staff")
    response = client.get("/menu")
    assert b"Croquetas" in response.data
    assert b"Sold out" in response.data
