import pytest
from werkzeug.security import generate_password_hash

from db import get_db


TEST_PASSWORD = "test-pass"


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "pytest-only-key")
    from app import app as flask_app

    monkeypatch.setitem(flask_app.config, "TESTING", True)
    monkeypatch.setitem(flask_app.config, "DATABASE", tmp_path / "test.sqlite")
    monkeypatch.setitem(flask_app.config, "SECRET_KEY", "pytest-only-key")

    with flask_app.app_context():
        connection = get_db()
        with flask_app.open_resource("schema.sql") as schema:
            connection.executescript(schema.read().decode("utf-8"))

        password_hash = generate_password_hash(TEST_PASSWORD)
        connection.executemany(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            [
                ("test_customer", password_hash, "customer"),
                ("test_staff", password_hash, "staff"),
            ],
        )
        connection.commit()

    return flask_app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def login(client):
    def sign_in(username, password=TEST_PASSWORD):
        return client.post(
            "/login",
            data={"username": username, "password": password},
        )

    return sign_in