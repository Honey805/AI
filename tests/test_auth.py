"""
Automated tests for user registration, authentication, hashing, and route protection.
"""
import pytest
from werkzeug.security import check_password_hash
from services.db import query_one

def test_password_hashing():
    user = query_one("SELECT password_hash FROM users WHERE username = %s", ('student',))
    assert user is not None
    assert user['password_hash'] != 'student123'
    assert check_password_hash(user['password_hash'], 'student123')
    assert not check_password_hash(user['password_hash'], 'wrongpassword')

def test_user_registration(client):
    import time
    ts = int(time.time() * 1000)
    uname = f"newuser_{ts}"
    uemail = f"newuser_{ts}@navratriai.edu"
    res = client.post('/register', data={
        'username': uname,
        'email': uemail,
        'full_name': 'Test Dancer',
        'password': 'password123',
        'confirm_password': 'password123'
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b'Registration successful' in res.data
    
    # Verify in DB
    created = query_one("SELECT * FROM users WHERE username = %s", (uname,))
    assert created is not None
    assert created['full_name'] == 'Test Dancer'

def test_registration_validation(client):
    # Short password
    res = client.post('/register', data={
        'username': 'shortpw',
        'email': 'short@example.com',
        'full_name': 'Short',
        'password': '123',
        'confirm_password': '123'
    }, follow_redirects=True)
    assert b'Password must be at least 6 characters long' in res.data

    # Password mismatch
    res2 = client.post('/register', data={
        'username': 'mismatch',
        'email': 'mismatch@example.com',
        'full_name': 'Mismatch',
        'password': 'password123',
        'confirm_password': 'different123'
    }, follow_redirects=True)
    assert b'Passwords do not match' in res2.data

def test_login_success(client):
    res = client.post('/login', data={
        'username_or_email': 'student',
        'password': 'student123'
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b'Welcome back' in res.data

def test_login_invalid_password(client):
    res = client.post('/login', data={
        'username_or_email': 'student',
        'password': 'wrongpassword'
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b'Invalid credentials' in res.data

def test_protected_routes_unauthenticated(client):
    # Trying to access dashboard without logging in
    res = client.get('/dashboard', follow_redirects=True)
    assert b'Please log in to access this feature' in res.data
    assert b'Sign In' in res.data
