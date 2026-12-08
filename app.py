
from flask import Flask, Response

app = Flask(__name__)


@app.route("/")
def home():
    return Response("Welcome to Kofi Café", mimetype="text/plain")


@app.route("/about")
def about():
    return Response(
        "Kofi Café serves fresh coffee and pastries.",
        mimetype="text/plain",
    )
