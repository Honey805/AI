"""
Authentication routes and authorization decorators for Navratri AI Stylist.
"""
from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from services.db import query_one, execute_insert, execute_update

auth_bp = Blueprint('auth', __name__)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this feature.', 'warning')
            return redirect(url_for('auth.login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            flash('Administrator authentication required.', 'danger')
            return redirect(url_for('admin.login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        full_name = request.form.get('full_name', '').strip()

        # Validation
        if not username or not email or not password or not full_name:
            flash('All fields are required.', 'danger')
            return render_template('register.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'danger')
            return render_template('register.html')
            
        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('register.html')

        # Check existing
        existing_user = query_one("SELECT id FROM users WHERE username = %s OR email = %s", (username, email))
        if existing_user:
            flash('Username or email is already registered.', 'danger')
            return render_template('register.html')

        # Create user
        pw_hash = generate_password_hash(password)
        user_id = execute_insert(
            "INSERT INTO users (username, email, password_hash, full_name) VALUES (%s, %s, %s, %s)",
            (username, email, pw_hash, full_name)
        )
        
        session['user_id'] = user_id
        session['username'] = username
        session['full_name'] = full_name
        flash('Registration successful! Welcome to Navratri AI Stylist.', 'success')
        return redirect(url_for('dashboard.index'))

    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        login_input = request.form.get('username_or_email', '').strip()
        password = request.form.get('password', '')

        if not login_input or not password:
            flash('Please enter your username/email and password.', 'warning')
            return render_template('login.html')

        user = query_one(
            "SELECT * FROM users WHERE username = %s OR email = %s",
            (login_input, login_input.lower())
        )

        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['full_name'] = user['full_name']
            flash(f"Welcome back, {user['full_name']}!", 'success')
            
            next_page = request.args.get('next')
            if next_page and not next_page.startswith('/admin'):
                return redirect(next_page)
            return redirect(url_for('dashboard.index'))
        else:
            flash('Invalid credentials. Please verify your details.', 'danger')

    return render_template('login.html')

@auth_bp.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('username', None)
    session.pop('full_name', None)
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('home.index'))

@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    user = query_one("SELECT * FROM users WHERE id = %s", (session['user_id'],))
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        new_password = request.form.get('new_password', '')
        
        if full_name:
            execute_update("UPDATE users SET full_name = %s WHERE id = %s", (full_name, user['id']))
            session['full_name'] = full_name
            
        if new_password:
            if len(new_password) < 6:
                flash('New password must be at least 6 characters long.', 'danger')
            else:
                pw_hash = generate_password_hash(new_password)
                execute_update("UPDATE users SET password_hash = %s WHERE id = %s", (pw_hash, user['id']))
                flash('Password updated successfully.', 'success')

        flash('Profile settings saved.', 'success')
        return redirect(url_for('auth.profile'))

    return render_template('profile.html', user=user)
