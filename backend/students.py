from flask import Blueprint, request, jsonify, session, render_template

from database import get_supabase_client
from auth import login_required

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)


students_bp = Blueprint("students", __name__)


# -------------------------
# STUDENT DASHBOARD
# -------------------------

@students_bp.route("/api/student/dashboard")
@login_required
def student_dashboard():

    if session.get("role") != "student":
        return jsonify({
            "message": "Student access only"
        }), 403

    return jsonify({
        "message": "Welcome to Student Dashboard",
        "username": session["username"]
    })


@students_bp.route("/student/dashboard")
@login_required
def student_dashboard_page():

    if session.get("role") != "student":
        return jsonify({
            "message": "Student access only"
        }), 403

    return render_template("student_dashboard.html")


# -------------------------
# VIEW OWN STUDENT PROFILE
# -------------------------

@students_bp.route("/api/student/profile", methods=["GET"])
@login_required
def student_profile():

    if session.get("role") != "student":
        return jsonify({
            "message": "Student access only"
        }), 403

    try:

        supabase = get_supabase_client()
        user_id = session["user_id"]

        result = (
            supabase.table("users")
            .select("user_id, username, email, role")
            .eq("user_id", user_id)
            .eq("role", "student")
            .limit(1)
            .execute()
        )

        if not result.data:
            return jsonify({
                "message": "Student profile not found"
            }), 404

        return jsonify({
            "student": result.data[0]
        }), 200

    except Exception as e:

        print("SUPABASE ERROR:", repr(e))

        return jsonify({
            "message": "Unable to retrieve profile"
        }), 500


# -------------------------
# UPDATE OWN STUDENT PROFILE
# -------------------------

@students_bp.route("/api/student/profile", methods=["PUT"])
@login_required
def update_own_profile():

    if session.get("role") != "student":
        return jsonify({
            "message": "Student access only"
        }), 403

    data = request.get_json(silent=True) or {}

    username = data.get("username", "").strip()
    email = data.get("email", "").strip().lower()

    if not username or not email:
        return jsonify({
            "message": "Username and email are required"
        }), 400

    try:

        supabase = get_supabase_client()
        user_id = session["user_id"]

        result = (
            supabase.table("users")
            .update({
                "username": username,
                "email": email
            })
            .eq("user_id", user_id)
            .eq("role", "student")
            .select("user_id")
            .execute()
        )

        if not result.data:
            return jsonify({
                "message": "Student profile not found"
            }), 404

        session["username"] = username

        return jsonify({
            "message": "Profile updated successfully"
        }), 200

    except Exception as e:

        print("SUPABASE ERROR:", repr(e))

        return jsonify({
            "message": "Unable to update profile. Check whether the email already exists."
        }), 500


# -------------------------
# CHANGE STUDENT PASSWORD
# -------------------------

@students_bp.route("/api/student/change-password", methods=["PUT"])
@login_required
def change_password():

    if session.get("role") != "student":
        return jsonify({
            "message": "Student access only"
        }), 403

    data = request.get_json(silent=True) or {}

    current_password = data.get("current_password", "")
    new_password = data.get("new_password", "")

    if not current_password or not new_password:
        return jsonify({
            "message": "Both passwords are required"
        }), 400

    if len(new_password) < 12:
        return jsonify({
            "message": "New password must contain at least 12 characters"
        }), 400

    try:

        supabase = get_supabase_client()
        user_id = session["user_id"]

        result = (
            supabase.table("users")
            .select("password_hash")
            .eq("user_id", user_id)
            .eq("role", "student")
            .limit(1)
            .execute()
        )

        if not result.data:
            return jsonify({
                "message": "Student not found"
            }), 404

        user = result.data[0]

        if not check_password_hash(
            user["password_hash"],
            current_password
        ):
            return jsonify({
                "message": "Current password is incorrect"
            }), 401

        new_password_hash = generate_password_hash(new_password)

        supabase.table("users").update({
            "password_hash": new_password_hash
        }).eq("user_id", user_id).eq("role", "student").execute()

        return jsonify({
            "message": "Password changed successfully"
        }), 200

    except Exception as e:

        print("SUPABASE ERROR:", repr(e))

        return jsonify({
            "message": "Unable to change password"
        }), 500


# -------------------------
# B.TECH SEMESTER PAGES
# -------------------------

@students_bp.route("/btech")
def btech():
    return render_template("btech.html")


# -------------------------
# SEMESTER 1 TO 8
# -------------------------

@students_bp.route("/student/semester-1")
def semester1():
    return render_template("student/semester 1.html")


@students_bp.route("/student/semester-2")
def semester2():
    return render_template("student/semester 2.html")


@students_bp.route("/student/semester-3")
def semester3():
    return render_template("student/semester 3.html")


@students_bp.route("/student/semester-4")
def semester4():
    return render_template("student/semester 4.html")


@students_bp.route("/student/semester-5")
def semester5():
    return render_template("student/semester 5.html")


@students_bp.route("/student/semester-6")
def semester6():
    return render_template("student/semester 6.html")


@students_bp.route("/student/semester-7")
def semester7():
    return render_template("student/semester 7.html")


@students_bp.route("/student/semester-8")
def semester8():
    return render_template("student/semester 8.html")