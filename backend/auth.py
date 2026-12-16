from flask import Blueprint, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
from flask_wtf.csrf import generate_csrf
from functools import wraps

from database import get_supabase_client
import secrets
import smtplib
from email.message import EmailMessage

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

    try:

        supabase = get_supabase_client()

        existing = (
            supabase.table("users")
            .select("user_id")
            .eq("email", email)
            .limit(1)
            .execute()
        )

        if existing.data:
            return jsonify({
                "message": "Email already registered"
            }), 409

        result = (
            supabase.table("users")
            .insert({
                "username": username,
                "email": email,
                "password_hash": password_hash,
                "role": "student"
            })
            .execute()
        )

        return jsonify({
            "message": "Registration successful"
        }), 201

    except Exception as e:

        print("Registration error:", e)

        return jsonify({
            "message": "Registration failed"
        }), 500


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

    try:

        supabase = get_supabase_client()

        result = (
            supabase.table("users")
            .select("user_id, username, email, password_hash, role")
            .eq("email", email)
            .limit(1)
            .execute()
        )

        if not result.data:
            return jsonify({
                "message": "Invalid email or password"
            }), 401

        user = result.data[0]

        if not check_password_hash(
            user["password_hash"],
            password
        ):
            return jsonify({
                "message": "Invalid email or password"
            }), 401

        session.clear()
        session.permanent = True

        session["user_id"] = user["user_id"]
        session["username"] = user["username"]
        session["role"] = user["role"]

        return jsonify({
            "message": "Login successful",
            "user": {
                "id": user["user_id"],
                "username": user["username"],
                "email": user["email"],
                "role": user["role"]
            }
        })

    except Exception as e:

        print("Login error:", e)

        return jsonify({
            "message": "Login failed"
        }), 500


# =================================
# LOGIN REQUIRED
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
# ADMIN REQUIRED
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
        "success": True,
        "message": "Logged out successfully"
    }), 200

#forget password


@auth_bp.route("/api/forgot-password", methods=["POST"])
def forgot_password():
     data = request.get_json(silent=True) or {}
     email = data.get("email", "").strip().lower()
     password = data.get("password", "")
 
     if not email or not password:
         return jsonify({
             "message": "All fields are required"
         }), 400
 
     if len(password) < 8:
         return jsonify({
             "message": "Password must contain at least 8 characters"
         }), 400
 
     new_password_hash = generate_password_hash(password)
 
     try:
 
        supabase = get_supabase_client()

        result = (
        supabase.table("users")
        .update({
        "password_hash": new_password_hash
        })
        .eq("email", email)
        .execute()
        )
 
        return jsonify({
             "message": "Resetpassword successful"
         }), 201
 
     except Exception as e:
 
         print("Resetpassword error:", e)
 
         return jsonify({
             "message": "Resetpassword failed"
         }), 500
 