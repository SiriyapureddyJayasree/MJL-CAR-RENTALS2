import os
import smtplib
from email.message import EmailMessage


def _send_email(to_address, subject, body):
    host = os.getenv('MAIL_SERVER', '').strip()
    username = os.getenv('MAIL_USERNAME', '').strip()
    password = os.getenv('MAIL_PASSWORD', '').strip()
    sender = os.getenv('MAIL_DEFAULT_SENDER', username).strip()
    if not all((host, username, password, sender)):
        raise RuntimeError('Email is not configured. Add MAIL_SERVER, MAIL_USERNAME, MAIL_PASSWORD and MAIL_DEFAULT_SENDER to your environment.')

    message = EmailMessage()
    message['Subject'] = subject
    message['From'] = sender
    message['To'] = to_address
    message.set_content(body)
    port = int(os.getenv('MAIL_PORT', '587'))
    timeout = int(os.getenv('MAIL_TIMEOUT', '15'))
    with smtplib.SMTP(host, port, timeout=timeout) as server:
        server.ehlo()
        if os.getenv('MAIL_USE_TLS', '1') == '1':
            server.starttls()
            server.ehlo()
        server.login(username, password)
        server.send_message(message)


def send_booking_otp(user, booking, otp):
    body = (
        f"Hello {user.name},\n\n"
        f"Your DriveEase verification code is: {otp}\n\n"
        "This code expires in 5 minutes and can be used only once. "
        "Do not share this code with anyone.\n\n"
        f"Booking reference: {booking.reference}\n"
        f"Car: {booking.car.name}\n"
        f"Route: {booking.source} to {booking.destination}\n\n"
        "If you did not request this booking, you can ignore this email.\n\n"
        "MJL Car Rentals / DriveEase"
    )
    _send_email(user.email, f"DriveEase booking verification - {booking.reference}", body)


def send_booking_confirmation(user, booking):
    body = (
        f"Hello {user.name},\n\n"
        "Your email has been verified and your booking request has been received.\n\n"
        f"Booking reference: {booking.reference}\n"
        f"Car: {booking.car.name}\n"
        f"Rental type: {booking.rental_type}\n"
        f"Source / pickup: {booking.source}\n"
        f"Destination: {booking.destination}\n"
        f"Pickup date: {booking.pickup_date.strftime('%d %b %Y')}\n"
        f"Return date: {booking.return_date.strftime('%d %b %Y')}\n"
        f"Rental duration: {booking.days} day(s)\n"
        f"Rate: INR {booking.car.price_per_day:,} per day\n"
        f"Estimated rental amount: INR {booking.total_amount:,}\n"
        "Booking status: Pending admin approval\n\n"
        "No payment has been collected. The amount shown is the rental estimate "
        "based on the selected car's daily rate and rental dates. Any additional "
        "charges, if applicable, will be communicated before confirmation.\n\n"
        "Thank you for choosing MJL Car Rentals / DriveEase."
    )
    _send_email(user.email, f"DriveEase booking details - {booking.reference}", body)
