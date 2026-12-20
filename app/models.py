from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from .extensions import db, login_manager

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(160), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='customer')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    bookings = db.relationship('Booking', backref='customer', lazy=True)
    def set_password(self, password): self.password_hash = generate_password_hash(password)
    def check_password(self, password): return check_password_hash(self.password_hash, password)

class Car(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    brand = db.Column(db.String(80), nullable=False)
    category = db.Column(db.String(30), nullable=False, default='Indian')
    price_per_day = db.Column(db.Integer, nullable=False)
    seats = db.Column(db.Integer, nullable=False, default=5)
    fuel = db.Column(db.String(30), default='Petrol')
    transmission = db.Column(db.String(30), default='Manual')
    image_url = db.Column(db.String(500), nullable=False)
    description = db.Column(db.String(300), default='Comfortable and reliable for your next journey.')
    active = db.Column(db.Boolean, default=True, nullable=False)
    bookings = db.relationship('Booking', backref='car', lazy=True)

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    reference = db.Column(db.String(24), unique=True, nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    car_id = db.Column(db.Integer, db.ForeignKey('car.id'), nullable=False)
    pickup_city = db.Column(db.String(100), nullable=False)  # retained for older records
    source = db.Column(db.String(150), nullable=False, default='')
    destination = db.Column(db.String(150), nullable=False, default='')
    rental_type = db.Column(db.String(30), nullable=False)
    pickup_date = db.Column(db.Date, nullable=False)
    return_date = db.Column(db.Date, nullable=False)
    days = db.Column(db.Integer, nullable=False)
    total_amount = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(30), nullable=False, default='Awaiting OTP')
    email_verified_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    otp_verification = db.relationship('BookingOTP', backref='booking', uselist=False, cascade='all, delete-orphan')

class BookingOTP(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('booking.id'), nullable=False, unique=True, index=True)
    otp_hash = db.Column(db.String(255), nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    attempts = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

@login_manager.user_loader
def load_user(user_id): return db.session.get(User, int(user_id))
