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