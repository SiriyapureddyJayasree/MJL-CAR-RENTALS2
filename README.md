# MJL Car Rentals — DriveEase (Full-stack)

A Flask-based car rental booking application built from the DriveEase student demo concept. It includes customer registration/login, a shared SQL database, car browsing/filtering, date-aware booking requests, customer booking history/cancellation, and an administrator dashboard for fleet and booking management.

## Features
- Responsive DriveEase-style frontend.
- Server-side registration/login with Werkzeug password hashing and Flask-Login.
- CSRF protection on forms.
- SQLAlchemy models for users, cars and bookings.
- SQLite for local development; PostgreSQL supported through `DATABASE_URL`.
- Car search, category filter and price sorting.
- Booking requests with source/destination, date validation and overlapping reservation checks.
- Email OTP verification before a booking request is accepted (6 digits, 5-minute expiry, one-time use, maximum 5 attempts).
- A rental-details email after successful OTP verification, including route, dates, car, duration and estimated amount.
- Customer booking history and cancellation.
- Admin-only fleet activation/deactivation, add-car form, booking status management and summary statistics.
- Seeded sample fleet on first launch.

## Run locally (Windows PowerShell)
1. Install Python 3.10 or newer.
2. Open this folder in Terminal.
3. Create and activate a virtual environment:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
4. Install packages:
   ```powershell
   pip install -r requirements.txt
   ```
5. Copy `.env.example` to `.env`. Change `SECRET_KEY` to a long random value. SQLite works by default.
6. Configure the SMTP values in `.env`. For Gmail, enable 2-Step Verification and create a Google App Password; use that app password as `MAIL_PASSWORD`, not your normal Gmail password. Email delivery will not work until these values are valid.
7. Create the first administrator:
   ```powershell
   flask --app run.py create-admin
   ```
   Choose a strong password of at least 10 characters. Do not use a public/shared admin password.
8. Start the server:
   ```powershell
   python run.py
   ```
9. Visit http://127.0.0.1:5000

The app creates its database and sample cars automatically on first run. The local SQLite database is stored under `instance/`.

## Deploy (Render + PostgreSQL)
1. Push this project to a new GitHub repository. Do not commit `.env` or database files.
2. Create a PostgreSQL database on Supabase or another PostgreSQL provider and copy its connection string.
3. Create a Render **Web Service** from the repository.
4. Set:
   - Build command: `pip install -r requirements.txt`
   - Start command: `gunicorn run:app`
5. Add environment variables in Render:
   - `SECRET_KEY`: a long random secret (never share it)
   - `DATABASE_URL`: PostgreSQL connection string
   - `COOKIE_SECURE`: `1`
   - `MAIL_SERVER`, `MAIL_PORT`, `MAIL_USE_TLS`, `MAIL_USERNAME`, `MAIL_PASSWORD`, `MAIL_DEFAULT_SENDER`: your SMTP provider settings
6. Deploy. In the Render service shell, run `flask --app run.py create-admin` once to create the first admin.
7. Keep the database connection string and secret only in the hosting provider's environment settings.

Free hosting/database tiers have usage limits and may sleep, pause, or change. Verify current provider limits before deployment. Do not store production data in the local SQLite file on ephemeral hosting.

## Important production notes
- Booking prices are estimates calculated from the listed per-day rate and number of calendar days (pickup and return dates inclusive).
- The application does not collect payments. Add a payment provider only after merchant/KYC setup and server-side payment verification.
- SMS, identity/license verification, document upload, refunds, taxes, insurance, driver scheduling and audit logs are not included. Email OTP and rental confirmation emails require valid SMTP settings.
- Before accepting real customers, add verified contact workflows, rental terms, privacy policy, secure backups, rate limiting, monitoring, stronger admin controls, and professional security review.
- Seeded vehicles, prices and images are illustrative. Replace them with accurate fleet information and licensed images before public commercial use.

## Project structure
```
DriveEase-Complete/
├── app/
│   ├── __init__.py
│   ├── extensions.py
│   ├── models.py
│   ├── seed.py
│   ├── auth.py
│   ├── email_service.py
│   ├── main.py
│   ├── admin.py
│   ├── templates/
│   │   └── verify_booking.html
│   └── static/
├── instance/              # local SQLite database (ignored by Git)
├── .env.example
├── .gitignore
├── requirements.txt
└── run.py
```
