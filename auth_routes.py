from flask import Blueprint, request, jsonify, session, redirect, url_for, render_template
from werkzeug.security import generate_password_hash, check_password_hash
import os
import csv
from functools import wraps

# Initialize Blueprint
auth_bp = Blueprint('auth', __name__)

# User model
class User:
    def __init__(self, username, password_hash):
        self.username = username
        self.password_hash = password_hash

    @classmethod
    def get_user(cls, username):
        try:
            with open('users.csv', 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row['username'] == username:
                        return cls(row['username'], row['password_hash'])
        except FileNotFoundError:
            pass
        return None

def init_users_file():
    if not os.path.exists('users.csv'):
        with open('users.csv', 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['username', 'password_hash'])
            writer.writeheader()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session or not session.get('logged_in'):
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated_function

@auth_bp.route('/login_page')
def login_page():
    return render_template('login.html')

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '')
    
    if not username or not password:
        return jsonify({'success': False, 'error': 'Username and password are required'}), 400
    
    user = User.get_user(username)
    if user and check_password_hash(user.password_hash, password):
        session['username'] = user.username
        session['logged_in'] = True
        return jsonify({'success': True, 'username': user.username})
    
    return jsonify({'success': False, 'error': 'Invalid username or password'}), 401

@auth_bp.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '')
    
    if len(username) < 4:
        return jsonify({'success': False, 'error': 'Username must be at least 4 characters'}), 400
    if len(password) < 8:
        return jsonify({'success': False, 'error': 'Password must be at least 8 characters'}), 400
    
    init_users_file()
    
    if User.get_user(username):
        return jsonify({'success': False, 'error': 'Username already exists'}), 409
    
    with open('users.csv', 'a', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['username', 'password_hash'])
        writer.writerow({
            'username': username,
            'password_hash': generate_password_hash(password)
        })
    
    session['username'] = username
    session['logged_in'] = True
    return jsonify({'success': True})

@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth.login_page'))

@auth_bp.route('/check_auth')
def check_auth():
    if 'username' in session and session.get('logged_in'):
        return jsonify({'authenticated': True, 'username': session['username']})
    return jsonify({'authenticated': False})