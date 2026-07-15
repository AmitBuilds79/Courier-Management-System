
from flask import Flask, render_template, request, redirect, url_for, flash, session
import os
from werkzeug.utils import secure_filename
from flask_mail import Mail, Message
from config import Config
from models import db, User, Courier

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
mail = Mail(app)

with app.app_context():
    db.create_all()


# ---------------- HOME ----------------
@app.route("/")
def home():
    return "<h1>Courier Management System</h1>"


# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        fullname = request.form["fullname"]
        email = request.form["email"]
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if password != confirm_password:
            flash("Passwords do not match!")
            return redirect(url_for("register"))

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            flash("Email already registered!")
            return redirect(url_for("register"))

        user = User(
            fullname=fullname,
            email=email,
            password=password
        )

        db.session.add(user)
        db.session.commit()

        flash("Registration Successful!")
        return redirect(url_for("login"))

    return render_template("register.html")



# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(
            email=email,
            password=password
        ).first()

        if user:
            session["user_id"] = user.id
            session["user_name"] = user.fullname
            flash("Login Successful!")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid Email or Password!")

    return render_template("login.html")


# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    return render_template("dashboard.html")
# ---------------- ADD COURIER ----------------
@app.route("/add-courier", methods=["GET", "POST"])
def add_courier():

    if request.method == "POST":

        image = request.files.get("parcel_image")
        filename = ""

        if image and image.filename:
            filename = secure_filename(image.filename)
            image.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

        courier = Courier(
            sender_name=request.form["sender_name"],
            receiver_name=request.form["receiver_name"],
            receiver_mobile=request.form["receiver_mobile"],
            receiver_address=request.form["receiver_address"],
            parcel_type=request.form["parcel_type"],
            parcel_weight=float(request.form["parcel_weight"]),
            courier_charges=float(request.form["courier_charges"]),
            booking_date=request.form["booking_date"],
            expected_delivery_date=request.form["expected_delivery_date"],
            remarks=request.form["remarks"],
            parcel_image=filename
        )

        db.session.add(courier)
        db.session.commit()
        print("Courier Saved Successfully")
        try:
            msg = Message(
                subject="Courier Booking Confirmation",
                sender=app.config["MAIL_USERNAME"],
                recipients=[app.config["roastmass79@gmail.com"]]
            )

            msg.body = f"""
Courier Booked Successfully

Sender: {courier.sender_name}
Receiver: {courier.receiver_name}
Parcel Type: {courier.parcel_type}
Status: Pending
Expected Delivery Date: {courier.expected_delivery_date}
"""

            mail.send(msg)
            print("MAIL SENT SUCCESSFULLY")

        except Exception as e:
            print("MAIL ERROR:", e)

        flash("Courier Added Successfully!")
        return redirect(url_for("couriers"))

    return render_template("add_courier.html")
# ---------------- VIEW COURIERS ----------------
@app.route("/couriers")
def couriers():

    page = request.args.get("page", 1, type=int)

    couriers = Courier.query.paginate(
        page=page,
        per_page=5
    )

    return render_template(
        "couriers.html",
        couriers=couriers
    )

# ---------------- SEARCH COURIER ----------------
@app.route("/search-courier")
def search_courier():

    keyword = request.args.get("keyword", "")
    page = request.args.get("page", 1, type=int)

    query = Courier.query

    if keyword:
        query = query.filter(
            (Courier.sender_name.contains(keyword)) |
            (Courier.receiver_name.contains(keyword)) |
            (Courier.parcel_type.contains(keyword)) |
            (Courier.delivery_status.contains(keyword))
        )

    couriers = query.paginate(
        page=page,
        per_page=5
    )

    return render_template(
        "couriers.html",
        couriers=couriers
    )


# ---------------- EDIT COURIER ----------------
@app.route("/edit-courier/<int:id>", methods=["GET", "POST"])
def edit_courier(id):

    courier = Courier.query.get_or_404(id)

    if request.method == "POST":

        courier.sender_name = request.form["sender_name"]
        courier.receiver_name = request.form["receiver_name"]
        courier.receiver_mobile = request.form["receiver_mobile"]
        courier.receiver_address = request.form["receiver_address"]
        courier.parcel_type = request.form["parcel_type"]
        courier.parcel_weight = float(request.form["parcel_weight"])
        courier.courier_charges = float(request.form["courier_charges"])
        courier.booking_date = request.form["booking_date"]
        courier.expected_delivery_date = request.form["expected_delivery_date"]
        courier.remarks = request.form["remarks"]
        courier.delivery_status = request.form["delivery_status"]

        db.session.commit()

        try:
            msg = Message(
                subject="Courier Status Updated",
                sender=app.config["MAIL_USERNAME"],
                recipients=[app.config["MAIL_USERNAME"]]
            )

            msg.body = f"""
Courier Status Updated

Sender: {courier.sender_name}
Receiver: {courier.receiver_name}
Parcel Type: {courier.parcel_type}
Delivery Status: {courier.delivery_status}
Expected Delivery Date: {courier.expected_delivery_date}
"""

            mail.send(msg)

        except Exception as e:
            print(e)

        flash("Courier Updated Successfully!")
        return redirect(url_for("couriers"))

    return render_template(
        "edit_courier.html",
        courier=courier
    )

# ---------------- DELETE COURIER ----------------
@app.route("/delete-courier/<int:id>")
def delete_courier(id):

    courier = Courier.query.get_or_404(id)

    db.session.delete(courier)
    db.session.commit()

    flash("Courier Deleted Successfully!")

    return redirect(url_for("couriers"))

# ---------------- LOGOUT ----------------

@app.route("/logout")
def logout():
    session.clear()
    flash("Logged Out Successfully!")
    return redirect(url_for("login"))

# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(debug=True)