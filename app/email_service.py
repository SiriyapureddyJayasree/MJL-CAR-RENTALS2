
import os
import json
import urllib.request
import urllib.error


def _send_email(to_address, subject, body):
    api_key = os.getenv("RESEND_API_KEY", "").strip()

    sender = os.getenv(
        "RESEND_FROM_EMAIL",
        "onboarding@resend.dev"
    ).strip()

    if not api_key:
        raise RuntimeError(
            "RESEND_API_KEY is not configured in Render."
        )

    if not to_address:
        raise RuntimeError("Recipient email address is missing.")

    payload = {
        "from": sender,
        "to": [to_address],
        "subject": subject,
        "text": body
    }

    request = urllib.request.Request(
        "https://api.resend.com/emails",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "DriveEase-MJL-Car-Rentals/1.0"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.loads(
                response.read().decode("utf-8")
            )

            print(
                "RESEND EMAIL ACCEPTED:",
                result.get("id", "No email ID returned")
            )

            return result

    except urllib.error.HTTPError as error:
        details = error.read().decode(
            "utf-8", errors="replace"
        )

        raise RuntimeError(
            f"Resend API HTTP {error.code}: {details}"
        ) from error

    except urllib.error.URLError as error:
        raise RuntimeError(
            f"Could not connect to Resend: {error.reason}"
        ) from error


def send_booking_otp(user, booking, otp):

    body = (
        f"Hello {user.name},\n\n"
        f"Your DriveEase verification code is: {otp}\n\n"
        "This code expires in 5 minutes and can be used only once. "
        "Do not share this code with anyone.\n\n"
        f"Booking reference: {booking.reference}\n"
        f"Car: {booking.car.name}\n"
        f"Route: {booking.source} to {booking.destination}\n\n"
        "If you did not request this booking, ignore this email.\n\n"
        "MJL Car Rentals / DriveEase"
    )

    return _send_email(
        user.email,
        f"DriveEase booking verification - {booking.reference}",
        body
    )


def send_booking_confirmation(user, booking):

    body = (
        f"Hello {user.name},\n\n"
        "Your email has been verified and your booking request received.\n\n"
        f"Booking reference: {booking.reference}\n"
        f"Car: {booking.car.name}\n"
        f"Rental type: {booking.rental_type}\n"
        f"Source: {booking.source}\n"
        f"Destination: {booking.destination}\n"
        f"Pickup date: {booking.pickup_date.strftime('%d %b %Y')}\n"
        f"Return date: {booking.return_date.strftime('%d %b %Y')}\n"
        f"Rental duration: {booking.days} day(s)\n"
        f"Rate: INR {booking.car.price_per_day:,} per day\n"
        f"Estimated amount: INR {booking.total_amount:,}\n"
        "Booking status: Pending admin approval\n\n"
        "No payment has been collected.\n\n"
        "Thank you for choosing MJL Car Rentals / DriveEase."
    )

    return _send_email(
        user.email,
        f"DriveEase booking details - {booking.reference}",
        body
    )
