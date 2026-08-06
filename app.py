import psycopg
import os
from urllib.parse import urlparse
from flask import Flask, render_template, request, session, redirect, flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "mysecretkey123"

database_url = os.environ.get("DATABASE_URL")

if database_url:
    conn = psycopg.connect(database_url)

else:
    conn = psycopg.connect(
        host="localhost",
        dbname="kotashop",
        user="postgres",
        password="maraganedzhae"
    )


cur = conn.cursor()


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

    if "user_id" not in session:
        return redirect("/login")

    name = request.form["name"]
    kota = request.form["kota"]
    user_id = session["user_id"]

    if not name or not kota:
        flash("Please fill in all fields.", "danger")
        return redirect("/")

    cur.execute(
        "INSERT INTO orders (name, favorite_kota, user_id) VALUES (%s, %s,%s)",
        (name, kota, user_id)
    )

    conn.commit()
    return f"Thank you {name}! your favorite kota is {kota}."


@app.route("/orders")
def orders():

    if "user_id" not in session:
        return redirect("/login")

    if session["role"] == "admin":
        cur.execute("SELECT * FROM orders")
    else:
        cur.execute("SELECT * FROM orders WHERE user_id=%s",
                    (session["user_id"],))

    orders = cur.fetchall()
    return render_template("orders.html", orders=orders)


@app.route("/update/<int:id>", methods=["POST"])
def update(id):
    kota = request.form["kota"]

    cur.execute(
        "UPDATE orders SET favorite_kota = %s WHERE id = %s",
        (kota, id)
    )
    conn.commit()
    return "Order updated!"


@app.route("/edit/<int:id>")
def edit(id):
    cur.execute(
        "SELECT * FROM orders WHERE id =%s", (id,)
    )
    order = cur.fetchone()
    return render_template("edit.html", order=order)


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":
        username = request.form["username"]

        password = generate_password_hash(request.form["password"])

        if not username or not request.form["password"]:
            flash("Username and password are required.", "danger")
            return redirect("/register")

        cur.execute("SELECT * FROM users WHERE username = %s",
                    (username,)
                    )

        existing_user = cur.fetchone()

        if existing_user:
            flash("Username already exists. Choose another one.", "warning")
            return redirect("/register")

        cur.execute("INSERT INTO users (username, password, role) VALUES( %s, %s, %s)",
                    (username, password,  "customer")
                    )

        conn.commit()

        flash("Registration Successful! Please log in.", "success")
        return redirect("/login")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        cur.execute(
            "SELECT * FROM users WHERE username = %s",
            (username,)
        )

        user = cur.fetchone()

        if user and check_password_hash(user[2], password):

            session["user_id"] = user[0]
            session["username"] = user[1]
            session["role"] = user[3]

            return redirect("/")

        flash("Invalid username or password.", "danger")
        return redirect("/login")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
