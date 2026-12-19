DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS menu_items;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
   role TEXT NOT NULL DEFAULT 'customer' CHECK (role IN ('customer', 'staff'))
);

CREATE TABLE menu_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    price_cents INTEGER NOT NULL CHECK (price_cents >= 0),
    available INTEGER NOT NULL DEFAULT 1 CHECK (available IN (0, 1))
);

CREATE TABLE orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    customer_name TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'received',
    notes TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    menu_item_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    FOREIGN KEY (order_id) REFERENCES orders(id),
    FOREIGN KEY (menu_item_id) REFERENCES menu_items(id)
);

INSERT INTO menu_items (id, name, category, price_cents, available)
VALUES
    (1, 'Cuban sandwich', 'Sandwiches', 850, 1),
    (2, 'Café con leche', 'Drinks', 350, 1),
    (3, 'Guava pastelito', 'Bakery', 275, 1),
    (4, 'Croquetas', 'Sides', 400, 0),
    (5, 'Medianoche sandwich', 'Sandwiches', 795, 1),
    (6, 'Cortadito', 'Drinks', 250, 1);

INSERT INTO orders (id, user_id, customer_name)
VALUES
    (1, NULL, 'Ana'),
    (2, NULL, 'Luis'),
    (3, NULL, 'María');

INSERT INTO order_items (order_id, menu_item_id, quantity)
VALUES
    (1, 1, 1),
    (2, 3, 2),
    (3, 6, 1);