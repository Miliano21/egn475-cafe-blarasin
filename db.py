import sqlite3

import click
from flask import current_app, g
from werkzeug.security import generate_password_hash

def get_db():
    if "db" not in g:
        connection = sqlite3.connect(current_app.config["DATABASE"])
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        g.db = connection

    return g.db


def close_db(error=None):
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


@click.command("init-db")
def init_db_command():
    click.confirm(
        "Reset the local database? Existing orders and menu changes will be deleted.",
        abort=True,
    )
    password = click.prompt(
        "New password for the staff account",
        hide_input=True,
        confirmation_prompt=True,
    )
    if len(password) < 8:
        raise click.ClickException("Use at least 8 characters for the staff password.")

    with current_app.open_resource("schema.sql") as schema:
        sql = schema.read().decode("utf-8")

    connection = get_db()
    try:
        connection.executescript("BEGIN;\n" + sql)
        connection.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            ("staff", generate_password_hash(password), "staff"),
        )
        connection.commit()
    except sqlite3.Error:
        connection.rollback()
        raise

    click.echo("Initialized the database and created the staff account.")


def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)