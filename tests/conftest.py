"""
Pytest configuration and fixtures for Navratri AI Stylist.
"""
import os
import sys
import pytest

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

# Set test environment
os.environ['DB_TYPE'] = 'sqlite'
os.environ['SECRET_KEY'] = 'test-secret-key-pytest'

from app import create_app
from database.init_db import init_database

@pytest.fixture(scope='session', autouse=True)
def setup_test_db():
    """Initializes and seeds database before running test suite."""
    init_database()

@pytest.fixture
def app():
    app = create_app()
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    return app

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def auth_client(client):
    """Client logged in as test student user."""
    client.post('/login', data={
        'username_or_email': 'student',
        'password': 'student123'
    }, follow_redirects=True)
    return client

@pytest.fixture
def admin_client(client):
    """Client logged in as administrator."""
    client.post('/admin/login', data={
        'username': 'admin',
        'password': 'admin123'
    }, follow_redirects=True)
    return client
