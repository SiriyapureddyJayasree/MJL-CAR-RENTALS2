from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, current_user
from sqlalchemy import func
from .extensions import db
from .models import User

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET','POST'])
def register():
    if current_user.is_authenticated: return redirect(url_for('main.index'))
    if request.method == 'POST':
        name=request.form.get('name','').strip(); email=request.form.get('email','').strip().lower(); password=request.form.get('password','')
        if len(name)<2 or len(password)<8:
            flash('Enter your name and a password with at least 8 characters.','error')
        elif User.query.filter(func.lower(User.email)==email).first():
            flash('An account with that email already exists.','error')
        else:
            user=User(name=name,email=email); user.set_password(password); db.session.add(user); db.session.commit(); login_user(user)
            flash('Welcome to DriveEase. Your account is ready.','success'); return redirect(url_for('main.index'))
    return render_template('auth.html', mode='register')

@auth_bp.route('/login', methods=['GET','POST'])
def login():
    if current_user.is_authenticated: return redirect(url_for('main.index'))
    if request.method == 'POST':
        email=request.form.get('email','').strip().lower(); password=request.form.get('password','')
        user=User.query.filter(func.lower(User.email)==email).first()
        if user and user.check_password(password):
            login_user(user); flash('You are signed in.','success'); return redirect(request.args.get('next') or url_for('main.index'))
        flash('Invalid email or password.','error')
    return render_template('auth.html', mode='login')

@auth_bp.post('/logout')
def logout():
    logout_user(); flash('You have been signed out.','success'); return redirect(url_for('main.index'))
