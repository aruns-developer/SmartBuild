from flask import Flask, render_template,request,redirect,session
import mysql.connector
import os
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash,check_password_hash
load_dotenv()

app = Flask(__name__)
app.secret_key=os.getenv("SECRET_KEY")
app.config["SESSION_PERMANENT"] = False

db = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", 3306)),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)

cursor = db.cursor()

# Create Main Admin
admin_phone = os.getenv("ADMIN_PHONE")
admin_password = os.getenv("ADMIN_PASSWORD")

if admin_phone and admin_password:
    cursor.execute(
        "SELECT id FROM admins WHERE phone = %s",
        (admin_phone,)
    )

    if cursor.fetchone() is None:
        password_hash = generate_password_hash(admin_password)

        cursor.execute("""
            INSERT INTO admins
            (full_name, phone, password_hash, role)
            VALUES (%s, %s, %s, %s)
        """, ("Main Admin", admin_phone, password_hash, "main_admin"))

        db.commit()

@app.route("/")
def home():
    return redirect("/home")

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

        db.ping(reconnect=True, attempts=3, delay=2)

        cursor = db.cursor()

        cursor.execute(sql, values)

        user = cursor.fetchone()

        if user:
            session["user_id"] = user[0]
            session.permanent = False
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
    if "user_id" not in session:
        return redirect("/login")

    cursor.execute("""
        SELECT id, name, category, brand, price, unit, description
FROM products
    """)

    products = cursor.fetchall()
    print("PRODUCTS FROM DATABASE:", products)

    return render_template("products.html", products=products)

@app.route("/workers")
def workers():
    if "user_id" not in session:
        return redirect("/login")

    cursor.execute("""
        SELECT name, work_type, phone, address, description
        FROM workers
    """)

    workers = cursor.fetchall()

    print("WORKERS DATA:", workers)

    return render_template("workers.html", workers=workers)


@app.route("/about-us")
def about():
    return render_template("about-us.html")


@app.route("/cost-estimator")
def cost_estimator():
    if "user_id" not in session:
        return redirect("/login")
    return render_template("cost-estimator.html")

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        phone = request.form["phone"]
        password = request.form["password"]

        cursor.execute(
            "SELECT id, full_name, phone, password_hash, role FROM admins WHERE phone = %s",
            (phone,)
        )
        admin = cursor.fetchone()

        if admin and check_password_hash(admin[3], password):
            session["admin_id"] = admin[0]
            session["admin_name"] = admin[1]
            session["admin_role"] = admin[4]

            return redirect("/admin/dashboard")

        return render_template(
            "admin_login.html",
            error="Invalid phone number or password"
        )

    return render_template("admin_login.html")

@app.route("/admin/dashboard")
def admin_dashboard():
    if "admin_id" not in session:
        return redirect("/admin/login")

    return render_template(
        "admin_dashboard.html",
        admin_name=session["admin_name"],
        admin_role=session["admin_role"]
    )
@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect("/admin/login")

@app.route("/admin/workers")
def admin_workers():
    if "admin_id" not in session:
        return redirect("/admin/login")

    cursor.execute("SELECT * FROM workers")
    workers = cursor.fetchall()

    return render_template(
        "admin_workers.html",
        workers=workers,
        admin_role=session["admin_role"]
    )



@app.route("/admin/workers/add", methods=["POST"])
def add_worker():
    if "admin_id" not in session:
        return redirect("/admin/login")

    if session.get("admin_role") != "main_admin":
        return "Permission Denied", 403

    name = request.form["name"]
    work_type = request.form["work_type"]
    phone = request.form["phone"]
    address = request.form["address"]
    description = request.form["description"]

    cursor.execute("""
        INSERT INTO workers
        (name, work_type, phone, address, description)
        VALUES (%s, %s, %s, %s, %s)
    """, (name, work_type, phone, address, description))

    db.commit()

    return redirect("/admin/workers")


@app.route("/admin/workers/edit/<int:worker_id>", methods=["POST"])
def edit_worker(worker_id):
    if "admin_id" not in session:
        return redirect("/admin/login")

    if session.get("admin_role") not in ["main_admin", "authorized_admin"]:
        return "Permission Denied", 403

    name = request.form["name"]
    work_type = request.form["work_type"]
    phone = request.form["phone"]
    address = request.form["address"]
    description = request.form["description"]

    cursor.execute("""
        UPDATE workers
        SET name=%s, work_type=%s, phone=%s,
            address=%s, description=%s
        WHERE id=%s
    """, (name, work_type, phone, address, description, worker_id))

    db.commit()

    return redirect("/admin/workers")


@app.route("/admin/workers/delete/<int:worker_id>", methods=["POST"])
def delete_worker(worker_id):
    if "admin_id" not in session:
        return redirect("/admin/login")

    if session.get("admin_role") != "main_admin":
        return "Permission Denied", 403

    cursor.execute(
        "DELETE FROM workers WHERE id = %s",
        (worker_id,)
    )

    db.commit()

    return redirect("/admin/workers")

@app.route("/admin/products")
def admin_products():
    if "admin_id" not in session:
        return redirect("/admin/login")

    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()

    return render_template(
        "admin_products.html",
        products=products,
        admin_role=session["admin_role"]
    )


@app.route("/admin/products/add", methods=["POST"])
def add_product():
    if "admin_id" not in session:
        return redirect("/admin/login")

    if session.get("admin_role") != "main_admin":
        return "Permission Denied", 403

    name = request.form["name"]
    category = request.form["category"]
    brand = request.form["brand"]
    price = request.form["price"]
    unit = request.form["unit"]
    description = request.form["description"]

    cursor.execute("""
        INSERT INTO products
        (name, category, brand, price, unit, description)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (name, category, brand, price, unit, description))

    db.commit()

    return redirect("/admin/products")

@app.route("/admin/products/edit/<int:product_id>", methods=["POST"])
def edit_product(product_id):
    if "admin_id" not in session:
        return redirect("/admin/login")

    if session.get("admin_role") not in ["main_admin", "authorized_admin"]:
        return "Permission Denied", 403

    name = request.form["name"]
    category = request.form["category"]
    brand = request.form["brand"]
    price = request.form["price"]
    unit = request.form["unit"]
    description = request.form["description"]

    cursor.execute("""
        UPDATE products
        SET name=%s, category=%s, brand=%s,
            price=%s, unit=%s, description=%s
        WHERE id=%s
    """, (name, category, brand, price, unit, description, product_id))

    db.commit()
    return redirect("/admin/products")

@app.route("/admin/products/delete/<int:product_id>", methods=["POST"])
def delete_product(product_id):
    if "admin_id" not in session:
        return redirect("/admin/login")

    if session.get("admin_role") != "main_admin":
        return "Permission Denied", 403

    cursor.execute(
        "DELETE FROM products WHERE id = %s",
        (product_id,)
    )

    db.commit()
    return redirect("/admin/products")

@app.route("/admin/authorized")
def authorized_admins():

    if "admin_id" not in session:
        return redirect("/admin/login")

    if session.get("admin_role") != "main_admin":
        return "Permission Denied", 403

    cursor.execute("""
        SELECT id, full_name, phone, role
        FROM admins
        WHERE role = 'authorized_admin'
    """)

    admins = cursor.fetchall()

    return render_template(
        "authorized_admins.html",
        admins=admins
    )

@app.route("/admin/authorized/add", methods=["POST"])
def add_authorized_admin():

    if "admin_id" not in session:
        return redirect("/admin/login")

    if session.get("admin_role") != "main_admin":
        return "Permission Denied", 403

    full_name = request.form["full_name"]
    phone = request.form["phone"]
    password = request.form["password"]

    cursor.execute(
        "SELECT id FROM admins WHERE phone = %s",
        (phone,)
    )

    if cursor.fetchone():
        return "This phone number already exists."

    password_hash = generate_password_hash(password)

    cursor.execute("""
        INSERT INTO admins
        (full_name, phone, password_hash, role)
        VALUES (%s, %s, %s, %s)
    """, (
        full_name,
        phone,
        password_hash,
        "authorized_admin"
    ))

    db.commit()

    return redirect("/admin/authorized")
@app.route("/admin/authorized/delete/<int:admin_id>", methods=["POST"])
def delete_authorized_admin(admin_id):

    if "admin_id" not in session:
        return redirect("/admin/login")

    if session.get("admin_role") != "main_admin":
        return "Permission Denied", 403

    cursor.execute("""
        DELETE FROM admins
        WHERE id = %s AND role = 'authorized_admin'
    """, (admin_id,))

    db.commit()

    return redirect("/admin/authorized")
@app.route("/logout")
def logout():
    session.pop("user_id", None)
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)