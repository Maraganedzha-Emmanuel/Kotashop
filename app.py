import psycopg
from flask import Flask, render_template, request

app = Flask(__name__)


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
    name = request.form["name"]
    kota = request.form["kota"]

    cur.execute(
        "INSERT INTO orders (name, favorite_kota) VALUES (%s, %s)",
        (name, kota)
    )

    conn.commit()
    return f"Thank you {name}! your favorite kota is {kota}."


@app.route("/orders")
def orders():
    cur.execute("SELECT * FROM orders")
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
        password = request.form["password"]

        cur.execute("INSERT INTO users (username, password, role) VALUES( %s, %s, %s)",
                    (username, password,  "customer")
                    )

        conn.commit()
        return "Registration Successful!"

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        cur.execute(
            "SELECT * FROM users WHERE username = %s AND password =%s",
            (username, password)
        )

        user = cur.fetchone()

        if user:
            return "Login Successful!"

        return "Invalid username or password."

    return render_template("login.html")


if __name__ == "__main__":
    app.run(debug=True)
