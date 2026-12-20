import os
from app import create_app

app = create_app()

@app.cli.command('create-admin')
def create_admin():
    """Create an administrator account interactively."""
    from getpass import getpass
    from app.models import User
    from app.extensions import db
    email = input('Admin email: ').strip().lower()
    name = input('Admin name: ').strip() or 'Administrator'
    password = getpass('Password (minimum 10 characters): ')
    if len(password) < 10:
        print('Password must be at least 10 characters.')
        return
    if User.query.filter_by(email=email).first():
        print('An account with that email already exists.')
        return
    user = User(name=name, email=email, role='admin')
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    print('Admin created successfully.')

if __name__ == '__main__':
    app.run(debug=os.getenv('FLASK_DEBUG') == '1')
