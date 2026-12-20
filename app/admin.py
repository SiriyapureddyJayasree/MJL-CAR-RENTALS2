from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from sqlalchemy import func
from .extensions import db
from .models import User, Car, Booking
admin_bp=Blueprint('admin',__name__)

def admin_required():
    if not current_user.is_authenticated or current_user.role!='admin': abort(403)

@admin_bp.get('/')
@login_required
def dashboard():
    admin_required()
    stats={'cars':Car.query.count(),'users':User.query.filter_by(role='customer').count(),'bookings':Booking.query.count(),'revenue':db.session.query(func.coalesce(func.sum(Booking.total_amount),0)).filter(Booking.status=='Confirmed').scalar()}
    bookings=Booking.query.filter(Booking.status!='Awaiting OTP').order_by(Booking.created_at.desc()).limit(30).all()
    return render_template('admin.html',stats=stats,cars=Car.query.order_by(Car.id.desc()).all(),bookings=bookings)

@admin_bp.post('/cars/save')
@login_required
def save_car():
    admin_required(); cid=request.form.get('id'); car=db.session.get(Car,int(cid)) if cid else Car()
    if cid and not car: abort(404)
    try:
        car.name=request.form['name'].strip(); car.brand=request.form['brand'].strip(); car.category=request.form['category']; car.price_per_day=int(request.form['price_per_day']); car.seats=int(request.form['seats']); car.fuel=request.form['fuel']; car.transmission=request.form['transmission']; car.image_url=request.form['image_url'].strip(); car.description=request.form.get('description','').strip()
        if not car.name or not car.brand or car.price_per_day<1 or car.seats<1 or not car.image_url: raise ValueError()
        if not cid: db.session.add(car)
        db.session.commit(); flash('Car saved.','success')
    except (ValueError,KeyError):
        db.session.rollback(); flash('Please enter valid car details.','error')
    return redirect(url_for('admin.dashboard'))

@admin_bp.post('/cars/<int:car_id>/toggle')
@login_required
def toggle_car(car_id):
    admin_required(); car=db.get_or_404(Car,car_id); car.active=not car.active; db.session.commit(); flash('Car availability updated.','success'); return redirect(url_for('admin.dashboard'))

@admin_bp.post('/bookings/<int:booking_id>/status')
@login_required
def booking_status(booking_id):
    admin_required(); booking=db.get_or_404(Booking,booking_id); status=request.form.get('status')
    if status not in ('Pending','Confirmed','Rejected','Cancelled'): abort(400)
    if status=='Confirmed':
        conflict=Booking.query.filter(Booking.id!=booking.id,Booking.car_id==booking.car_id,Booking.status=='Confirmed',Booking.pickup_date<=booking.return_date,Booking.return_date>=booking.pickup_date).first()
        if conflict: flash('Cannot confirm: another confirmed booking overlaps these dates.','error'); return redirect(url_for('admin.dashboard'))
    booking.status=status; db.session.commit(); flash('Booking status updated.','success'); return redirect(url_for('admin.dashboard'))
