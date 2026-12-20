
import logging
import secrets
from datetime import date, datetime, timedelta
from uuid import uuid4

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    abort
)
from flask_login import login_required, current_user
from sqlalchemy import or_
from werkzeug.security import generate_password_hash, check_password_hash

from .extensions import db
from .models import Car, Booking, BookingOTP
from .email_service import send_booking_otp, send_booking_confirmation


main_bp = Blueprint('main', __name__)


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

@main_bp.get('/')
def index():
    q = request.args.get('q', '').strip()
    category = request.args.get('category', 'all')
    sort = request.args.get('sort', 'featured')

    cars = Car.query.filter_by(active=True)

    if q:
        cars = cars.filter(
            or_(
                Car.name.ilike(f'%{q}%'),
                Car.brand.ilike(f'%{q}%')
            )
        )

    if category in ('Indian', 'Luxury'):
        cars = cars.filter_by(category=category)

    if sort == 'low':
        cars = cars.order_by(Car.price_per_day.asc())
    elif sort == 'high':
        cars = cars.order_by(Car.price_per_day.desc())
    else:
        cars = cars.order_by(Car.id.asc())

    return render_template(
        'index.html',
        cars=cars.all(),
        q=q,
        category=category,
        sort=sort
    )


# --------------------------------------------------
# CREATE BOOKING AND SEND OTP
# --------------------------------------------------

@main_bp.post('/book/<int:car_id>')
@login_required
def book(car_id):

    car = db.get_or_404(Car, car_id)

    if not car.active:
        abort(404)

    # Validate booking dates
    try:
        pickup = date.fromisoformat(
            request.form.get('pickup_date', '')
        )

        returned = date.fromisoformat(
            request.form.get('return_date', '')
        )

    except (ValueError, TypeError):
        flash(
            'Please select valid pickup and return dates.',
            'error'
        )
        return redirect(url_for('main.index'))

    # Read booking details
    source = request.form.get('source', '').strip()
    destination = request.form.get('destination', '').strip()
    rental = request.form.get('rental_type', 'Self-drive')

    # Validate booking details
    if (
        pickup < date.today()
        or returned < pickup
        or not source
        or not destination
        or len(source) > 150
        or len(destination) > 150
        or rental not in ('Self-drive', 'With driver')
    ):
        flash(
            'Check your source, destination, rental type and dates.',
            'error'
        )
        return redirect(url_for('main.index'))

    # Release expired OTP bookings
    stale_before = datetime.utcnow() - timedelta(minutes=6)

    stale_bookings = Booking.query.filter(
        Booking.status == 'Awaiting OTP',
        Booking.created_at < stale_before
    ).all()

    for stale_booking in stale_bookings:
        stale_booking.status = 'Cancelled'

        if stale_booking.otp_verification:
            db.session.delete(stale_booking.otp_verification)

    db.session.commit()

    # Check whether the car is already booked
    conflict = Booking.query.filter(
        Booking.car_id == car.id,
        Booking.status.in_([
            'Awaiting OTP',
            'Pending',
            'Confirmed'
        ]),
        Booking.pickup_date <= returned,
        Booking.return_date >= pickup
    ).first()

    if conflict:
        flash(
            'This car is already reserved for some or all of those dates. '
            'Please choose another date or car.',
            'error'
        )
        return redirect(url_for('main.index'))

    # Calculate rental amount
    days = (returned - pickup).days + 1

    # Create booking
    booking = Booking(
        reference='MJL-' + uuid4().hex[:8].upper(),
        user_id=current_user.id,
        car_id=car.id,
        pickup_city=source,
        source=source,
        destination=destination,
        rental_type=rental,
        pickup_date=pickup,
        return_date=returned,
        days=days,
        total_amount=days * car.price_per_day,
        status='Awaiting OTP'
    )

    # Generate six-digit OTP
    otp = f'{secrets.randbelow(1_000_000):06d}'

    verification = BookingOTP(
        booking=booking,
        otp_hash=generate_password_hash(otp),
        expires_at=datetime.utcnow() + timedelta(minutes=5),
        attempts=0
    )

    db.session.add(booking)
    db.session.add(verification)
    db.session.commit()

    # Send OTP using Resend email API
    try:
        send_booking_otp(current_user, booking, otp)

    except Exception:
        logging.exception('BOOKING OTP EMAIL FAILED')

        db.session.delete(verification)
        db.session.delete(booking)
        db.session.commit()

        flash(
            'We could not send the OTP email. '
            'Please check the email service configuration and try again.',
            'error'
        )

        return redirect(url_for('main.index'))

    flash(
        'A 6-digit verification code has been sent to your registered '
        'email address. It expires in 5 minutes.',
        'success'
    )

    return redirect(
        url_for('main.verify_booking', booking_id=booking.id)
    )


# --------------------------------------------------
# VERIFY BOOKING OTP
# --------------------------------------------------

@main_bp.route(
    '/booking/<int:booking_id>/verify',
    methods=['GET', 'POST']
)
@login_required
def verify_booking(booking_id):

    booking = db.get_or_404(Booking, booking_id)

    if booking.user_id != current_user.id:
        abort(403)

    if booking.status != 'Awaiting OTP':
        flash(
            'This booking no longer requires OTP verification.',
            'info'
        )
        return redirect(url_for('main.my_bookings'))

    verification = BookingOTP.query.filter_by(
        booking_id=booking.id
    ).first()

    if not verification:
        flash(
            'The verification request was not found. '
            'Please start a new booking.',
            'error'
        )
        return redirect(url_for('main.index'))

    if request.method == 'POST':

        otp = request.form.get('otp', '').strip()

        # Check OTP expiry
        if datetime.utcnow() > verification.expires_at:

            booking.status = 'Cancelled'
            db.session.delete(verification)
            db.session.commit()

            flash(
                'Your OTP has expired. Please start the booking again.',
                'error'
            )

            return redirect(url_for('main.index'))

        # Check maximum attempts
        if verification.attempts >= 5:

            booking.status = 'Cancelled'
            db.session.delete(verification)
            db.session.commit()

            flash(
                'Too many incorrect OTP attempts. '
                'Please start the booking again.',
                'error'
            )

            return redirect(url_for('main.index'))

        verification.attempts += 1

        # Validate entered OTP
        if (
            len(otp) != 6
            or not otp.isdigit()
            or not check_password_hash(verification.otp_hash, otp)
        ):

            remaining = 5 - verification.attempts

            if remaining <= 0:
                booking.status = 'Cancelled'
                db.session.delete(verification)

            db.session.commit()

            flash(
                'Incorrect OTP. '
                + (
                    f'{remaining} attempt(s) remaining.'
                    if remaining
                    else 'Please start a new booking.'
                ),
                'error'
            )

            if remaining:
                return redirect(
                    url_for(
                        'main.verify_booking',
                        booking_id=booking.id
                    )
                )

            return redirect(url_for('main.index'))

        # OTP successfully verified
        booking.status = 'Pending'
        booking.email_verified_at = datetime.utcnow()

        db.session.delete(verification)
        db.session.commit()

        # Send booking confirmation email
        try:
            send_booking_confirmation(current_user, booking)

            flash(
                'Email verified! Your booking details and estimated '
                'rental amount have been emailed to you. '
                'Your request is pending admin approval.',
                'success'
            )

        except Exception:
            logging.exception('BOOKING CONFIRMATION EMAIL FAILED')

            flash(
                'Email verified and booking saved, but the details '
                'email could not be delivered. '
                'Please contact MJL Car Rentals.',
                'error'
            )

        return redirect(url_for('main.my_bookings'))

    return render_template(
        'verify_booking.html',
        booking=booking
    )


# --------------------------------------------------
# CUSTOMER BOOKINGS
# --------------------------------------------------

@main_bp.get('/my-bookings')
@login_required
def my_bookings():

    bookings = Booking.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Booking.created_at.desc()
    ).all()

    return render_template(
        'bookings.html',
        bookings=bookings
    )


# --------------------------------------------------
# RESEND BOOKING DETAILS EMAIL
# --------------------------------------------------

@main_bp.post('/booking/<int:booking_id>/resend-details-email')
@login_required
def resend_booking_details_email(booking_id):

    booking = db.get_or_404(Booking, booking_id)

    if booking.user_id != current_user.id:
        abort(403)

    if (
        not booking.email_verified_at
        or booking.status not in ('Pending', 'Confirmed')
    ):
        abort(400)

    try:
        send_booking_confirmation(current_user, booking)

        flash(
            'Booking details email sent again.',
            'success'
        )

    except Exception:
        logging.exception('RESEND BOOKING DETAILS EMAIL FAILED')

        flash(
            'We could not send the email. '
            'Please check the email service configuration.',
            'error'
        )

    return redirect(url_for('main.my_bookings'))


# --------------------------------------------------
# CANCEL BOOKING
# --------------------------------------------------

@main_bp.post('/booking/<int:booking_id>/cancel')
@login_required
def cancel_booking(booking_id):

    booking = db.get_or_404(Booking, booking_id)

    if booking.user_id != current_user.id:
        abort(403)

    if booking.status not in (
        'Awaiting OTP',
        'Pending',
        'Confirmed'
    ):

        flash(
            'This booking can no longer be cancelled.',
            'error'
        )

    else:

        booking.status = 'Cancelled'

        if booking.otp_verification:
            db.session.delete(booking.otp_verification)

        db.session.commit()

        flash(
            'Booking cancelled.',
            'success'
        )

    return redirect(url_for('main.my_bookings'))
