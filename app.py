from flask import Flask, render_template, request
app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/menu")
def menu():
    return "<h1>Menu page</h1>"


@app.route("/about")
def about():
    return "<h1>About kota shop</h1>"


@app.route("/contact")
def content():
    return "<h1>contact</h1>"


@app.route("/order", methods=["POST"])
def order():
    name = request.form["name"]
    kota = request.form["kota"]
    return f"Thank you {name}! your favorite kota is {kota}."


if __name__ == "__main__":
    app.run(debug=True)
