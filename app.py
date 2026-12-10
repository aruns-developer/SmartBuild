from flask import Flask, render_template,request,redirect
import mysql.connector
import os
from dotenv import load_dotenv

app = Flask(__name__)
load_dotenv()
db = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", 3306)),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)

cursor = db.cursor()

@app.route("/")
def home():
    return redirect("/login")

@app.route("/home")
def home_page():
    return render_template("index.html")

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        phone = request.form["phone"]
        password = request.form["password"]

        sql = "SELECT * FROM users WHERE phone=%s AND password=%s"
        values = (phone, password)

        cursor.execute(sql, values)

        user = cursor.fetchone()

        if user:
            return redirect("/home")
        else:
            return "Invalid Phone Number or Password"

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        fullname = request.form["fullname"]
        phone = request.form["phone"]
        password = request.form["password"]

        cursor.execute(
            "SELECT * FROM users WHERE phone=%s",
            (phone,)
            )
        existing_user = cursor.fetchone()
        if existing_user:
            return "Phone Number Already Registered"

        sql = "INSERT INTO users(fullname, phone, password) VALUES (%s, %s, %s)"
        values = (fullname, phone, password)

        cursor.execute(sql, values)
        db.commit()

        return redirect("/login")

    return render_template("register.html")


@app.route("/products")
def products():
    return render_template("products.html")

@app.route("/workers")
def workers():
    return render_template("workers.html")

@app.route("/about-us")
def about():
    return render_template("about-us.html")

@app.route("/cost-estimator")
def cost_estimator():
    return render_template("cost-estimator.html")

if __name__ == "__main__":
    app.run(debug=True)