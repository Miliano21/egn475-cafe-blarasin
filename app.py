# Import Flask to create the web app and Response to send content to the browser.
from flask import Flask, Response

# Create the Flask app using the name of the current Python module.
app = Flask(__name__)


# Connect the home page URL to the function below.
@app.route("/")
# Define the function that handles requests to the home page.
def home():
    # Send the welcome message to the browser as plain text.
    return Response("Welcome to Kofi Café", mimetype="text/plain")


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