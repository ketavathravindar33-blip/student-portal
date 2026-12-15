from flask import (
    Blueprint,
    request,
    jsonify,
    session
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from flask_wtf.csrf import generate_csrf

from database import get_connection

from functools import wraps


# =================================
# AUTHENTICATION BLUEPRINT
# =================================

auth_bp = Blueprint("auth", __name__)


# =================================
# CSRF TOKEN
# =================================

@auth_bp.route("/api/csrf", methods=["GET"])
def csrf_token():

    return jsonify({
        "csrf_token": generate_csrf()
    })


# =================================
# STUDENT REGISTRATION
# =================================

@auth_bp.route("/api/register", methods=["POST"])
def register():

    data = request.get_json(silent=True) or {}

    username = data.get("username", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not username or not email or not password:

        return jsonify({
            "message": "All fields are required"
        }), 400

    if len(password) < 8:

        return jsonify({
            "message": "Password must contain at least 8 characters"
        }), 400

    password_hash = generate_password_hash(password)

    conn = None

    try:

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO Users
            (username, email, password_hash, role)
            VALUES (?, ?, ?, 'student')
            """,
            (username, email, password_hash)
        )

        conn.commit()

        return jsonify({
            "message": "Registration successful"
        }), 201

    except Exception as e:

        print("Registration error:", e)

        import traceback
        traceback.print_exc()

        if conn:
            conn.rollback()

        return jsonify({
            "message": "Registration failed"
        }), 400

    finally:

        if conn:
            conn.close()


# =================================
# LOGIN
# =================================

@auth_bp.route("/api/login", methods=["POST"])
def login():

    data = request.get_json(silent=True) or {}

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:

        return jsonify({
            "message": "Email and password are required"
        }), 400

    conn = None

    try:

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT user_id, username, email,
                   password_hash, role
            FROM Users
            WHERE email = ?
            """,
            (email,)
        )

        user = cursor.fetchone()

        if user is None:

            return jsonify({
                "message": "Invalid email or password"
            }), 401

        if not check_password_hash(
            user.password_hash,
            password
        ):

            return jsonify({
                "message": "Invalid email or password"
            }), 401

        session.clear()

        session.permanent = True

        session["user_id"] = user.user_id
        session["username"] = user.username
        session["role"] = user.role

        return jsonify({
            "message": "Login successful",
            "user": {
                "id": user.user_id,
                "username": user.username,
                "email": user.email,
                "role": user.role
            }
        })

    finally:

        if conn:
            conn.close()


# =================================
# LOGIN REQUIRED DECORATOR
# =================================

def login_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:

            return jsonify({
                "message": "Please login first"
            }), 401

        return function(*args, **kwargs)

    return wrapper


# =================================
# ADMIN REQUIRED DECORATOR
# =================================

def admin_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:

            return jsonify({
                "message": "Please login first"
            }), 401

        if session.get("role") != "admin":

            return jsonify({
                "message": "Admin access required"
            }), 403

        return function(*args, **kwargs)

    return wrapper


# =================================
# LOGOUT
# =================================

@auth_bp.route("/api/logout", methods=["POST"])
@login_required
def logout():

    session.clear()

    return jsonify({
        "message": "Logout successful"
    })