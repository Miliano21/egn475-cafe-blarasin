# Café Calle Ocho
A Flask and SQLite prototype for placing lunch pickup orders and coordinating the kitchen queue.

## Option A and users
Built for customers ordering lunch from a phone and café staff tracking and fulfilling orders.

## Features
- Browse the seeded menu, check availability, place pickup orders, and check progress.
- Staff can advance tickets from Received through Preparing and Ready to Picked Up.
- Staff can edit menu items, prices, and availability.

## Run locally
Requires Python 3.12. From PowerShell:

```powershell
git clone https://github.com/Miliano21/egn475-cafe-blarasin.git
cd egn475-cafe-blarasin
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:SECRET_KEY = .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
.\.venv\Scripts\python.exe -m flask --app app init-db
.\.venv\Scripts\python.exe -m flask --app app run
```

Run init-db only for a fresh database or a deliberate reset. It seeds six menu items and three sample orders and prompts for the staff password. Register a customer from the app. The staff username is staff. Open http://127.0.0.1:5000.

```powershell
.\.venv\Scripts\python.exe -m pytest
```

## Live demo
[Open Café Calle Ocho](https://miliano212.pythonanywhere.com/)

These disposable accounts are for the hosted classroom demo. Use sample pickup names and orders only.

| Role | Username | Access |
| --- | --- | --- |
| Customer | `cafe_demo` | Register a new customer, or request the demo sign-in. |
| Staff | `staff` | Request the staff demo sign-in. |

## Screenshots

| Menu | Place a pickup order |
| --- | --- |
| ![Live seeded menu](docs/screenshots/menu.jpg) | ![Live pickup order form](docs/screenshots/order.jpg) |

| Staff kitchen board | Staff menu admin |
| --- | --- |
| ![Kitchen board with status buttons](docs/screenshots/kitchen.jpg) | ![Add Menu Item form](docs/screenshots/admin.jpg) |

## AI assistance
Copilot drafted happy-path tests in Week 7. The suite was reviewed and run locally. For this assignment, ChatGPT checked the deployment prerequisites and drafted this README.

## Limitations and next steps
This classroom prototype handles pickup only. Payment is at pickup. Delivery, online checkout, notifications, and a multi-item cart are outside the current flow.
