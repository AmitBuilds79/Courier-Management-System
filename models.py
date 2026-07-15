from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# User Table
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fullname = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

# Courier Table
class Courier(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    sender_name = db.Column(db.String(100), nullable=False)
    receiver_name = db.Column(db.String(100), nullable=False)
    receiver_mobile = db.Column(db.String(15), nullable=False)
    receiver_address = db.Column(db.Text, nullable=False)

    parcel_type = db.Column(db.String(50), nullable=False)
    parcel_weight = db.Column(db.Float, nullable=False)
    courier_charges = db.Column(db.Float, nullable=False)

    booking_date = db.Column(db.String(20))
    expected_delivery_date = db.Column(db.String(20))

    delivery_status = db.Column(db.String(50), default="Pending")

    parcel_image = db.Column(db.String(200))
    remarks = db.Column(db.Text)