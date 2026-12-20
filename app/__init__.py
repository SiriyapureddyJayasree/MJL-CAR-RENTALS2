import os
from flask import Flask
from dotenv import load_dotenv
from .extensions import db, login_manager, csrf

def create_app():
    load_dotenv()
    app = Flask(__name__, instance_relative_config=True)
    os.makedirs(app.instance_path, exist_ok=True)
    database_url = os.getenv('DATABASE_URL', 'sqlite:///driveease.db')
    if database_url.startswith('postgres://'):
        database_url = database_url.replace('postgres://', 'postgresql://', 1)
    app.config.update(
        SECRET_KEY=os.getenv('SECRET_KEY', 'dev-only-change-this-secret'),
        SQLALCHEMY_DATABASE_URI=database_url,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE='Lax',
        SESSION_COOKIE_SECURE=os.getenv('COOKIE_SECURE', '0') == '1',
        MAX_CONTENT_LENGTH=3 * 1024 * 1024,
    )
    db.init_app(app); login_manager.init_app(app); csrf.init_app(app)
    from .auth import auth_bp
    from .main import main_bp
    from .admin import admin_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')
    with app.app_context():
        db.create_all()
        # create_all() does not add columns to an existing SQLite/PostgreSQL table.
        # Add the new booking route/verification fields safely for existing installs.
        from sqlalchemy import inspect, text
        columns = {column['name'] for column in inspect(db.engine).get_columns('booking')}
        dialect = db.engine.dialect.name
        additions = {
            'source': "VARCHAR(150) NOT NULL DEFAULT ''",
            'destination': "VARCHAR(150) NOT NULL DEFAULT ''",
            'email_verified_at': 'TIMESTAMP NULL',
        }
        for column_name, column_type in additions.items():
            if column_name not in columns:
                db.session.execute(text(f'ALTER TABLE booking ADD COLUMN {column_name} {column_type}'))
        db.session.commit()
        from .seed import seed_cars
        seed_cars()
    return app
