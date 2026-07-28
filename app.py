from flask import Flask, render_template, request, redirect, url_for, session, send_from_directory
import os
import sqlite3

app = Flask(__name__)
app.secret_key = "sabariyarts_secret_2026"
UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


@app.route("/")
def home():
    return render_template("index.html")



@app.route("/gallery")
def gallery():

    portraits = os.listdir("static/images/portraits")
    leafart = os.listdir("static/images/leaf_art")
    custom = os.listdir("static/images/custom")

    return render_template(
        "gallery.html",
        portraits=portraits,
        leafart=leafart,
        custom = custom
    )


@app.route("/gallery-admin")
def gallery_admin():

    if "admin" not in session:
        return redirect(url_for("login"))

    gallery = {

        "portraits": os.listdir("static/images/portraits"),

        "leaf_art": os.listdir("static/images/leaf_art"),

        "custom": os.listdir("static/images/custom")

    }

    return render_template(
        "gallery_admin.html",
        gallery=gallery
    )
@app.route("/upload-gallery", methods=["POST"])
def upload_gallery():

    if "admin" not in session:
        return redirect(url_for("login"))

    category = request.form["category"]
    photo = request.files["photo"]

    folder = os.path.join("static", "images", category)

    photo.save(os.path.join(folder, photo.filename))

    return redirect(url_for("gallery"))


@app.route("/delete-gallery/<category>/<filename>", methods=["POST"])
def delete_gallery(category, filename):

    if "admin" not in session:
        return redirect(url_for("login"))

    filepath = os.path.join(
        "static",
        "images",
        category,
        filename
    )

    if os.path.exists(filepath):
        os.remove(filepath)

    return redirect(url_for("gallery_admin"))

@app.route("/order")
def order():
    return render_template("order.html")


@app.route("/submit-order", methods=["POST"])
def submit_order():

    name = request.form["name"]
    phone = request.form["phone"]
    address = request.form["address"]

    artwork = request.form["artwork"]
    size = request.form["size"]
    delivery_date = request.form["delivery_date"]

    requirements = request.form["requirements"]

    photo = request.files["photo"]

    if photo:
        photo.save(os.path.join(app.config["UPLOAD_FOLDER"], photo.filename))

    connection = sqlite3.connect("orders.db")
    cursor = connection.cursor()

    cursor.execute("""
    INSERT INTO orders
    (name, phone, address, artwork, size, delivery_date, requirements, image)

    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (

        name,
        phone,
        address,
        artwork,
        size,
        delivery_date,
        requirements,
        photo.filename

    ))

    connection.commit()
    connection.close()

    return render_template(
        "thank_you.html",
        name=name,
        artwork=artwork
    )

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == "Sabariyarts" and password == "artzz@0912":

            session["admin"] = True

            return redirect(url_for("admin"))

        return render_template(
            "login.html",
            error="Invalid Username or Password"
        )

    return render_template(
        "login.html",
        error=""
    )
@app.route("/admin")
def admin():

    # Check if admin is logged in
    if "admin" not in session:
        return redirect(url_for("login"))

    connection = sqlite3.connect("orders.db")
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM orders")
    orders = cursor.fetchall()

    connection.close()

    return render_template("admin.html", orders=orders)


@app.route("/update-status/<int:order_id>", methods=["POST"])
def update_status(order_id):

    if "admin" not in session:
        return redirect(url_for("login"))

    status = request.form["status"]

    connection = sqlite3.connect("orders.db")
    cursor = connection.cursor()

    cursor.execute(
        "UPDATE orders SET status = ? WHERE id = ?",
        (status, order_id)
    )

    connection.commit()
    connection.close()

    return redirect(url_for("admin"))

@app.route("/delete-order/<int:order_id>", methods=["POST"])
def delete_order(order_id):

    if "admin" not in session:
        return redirect(url_for("login"))

    connection = sqlite3.connect("orders.db")
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM orders WHERE id = ?",
        (order_id,)
    )

    connection.commit()
    connection.close()

    return redirect(url_for("admin"))

@app.route("/logout")
def logout():

    session.pop("admin", None)

    return redirect(url_for("login"))


@app.route("/uploads/<filename>")
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


if __name__ == "__main__":
    app.run(debug=True)