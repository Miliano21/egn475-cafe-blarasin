import sqlite3

import click
from flask import current_app, g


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
    with current_app.open_resource("schema.sql") as schema:
        sql = schema.read().decode("utf-8")

    connection = get_db()
    try:
        connection.executescript("BEGIN;\n" + sql + "\nCOMMIT;")
    except sqlite3.Error:
        connection.rollback()
        raise

    click.echo("Initialized the database.")


def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)