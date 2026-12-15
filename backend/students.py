from flask import Blueprint, request, jsonify, session, render_template

from database import get_connection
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

    conn = None

    try:

        conn = get_connection()
        cursor = conn.cursor()

        user_id = session["user_id"]

        cursor.execute("""
            SELECT user_id, username, email, role
            FROM Users
            WHERE user_id = ? AND role = 'student'
        """, (user_id,))

        student = cursor.fetchone()

        if student is None:

            return jsonify({
                "message": "Student profile not found"
            }), 404

        return jsonify({
            "student": {
                "user_id": student.user_id,
                "username": student.username,
                "email": student.email,
                "role": student.role
            }
        }), 200

    except Exception as e:

        print("DATABASE ERROR:", repr(e))

        return jsonify({
            "message": "Unable to retrieve profile"
        }), 500

    finally:

        if conn:
            conn.close()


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

    conn = None

    try:

        conn = get_connection()
        cursor = conn.cursor()

        user_id = session["user_id"]

        cursor.execute("""
            UPDATE Users
            SET username = ?, email = ?
            WHERE user_id = ? AND role = 'student'
        """, (username, email, user_id))

        if cursor.rowcount == 0:

            return jsonify({
                "message": "Student profile not found"
            }), 404

        conn.commit()

        session["username"] = username

        return jsonify({
            "message": "Profile updated successfully"
        }), 200

    except Exception as e:

        print("DATABASE ERROR:", repr(e))

        if conn:
            conn.rollback()

        return jsonify({
            "message": "Unable to update profile"
        }), 500

    finally:

        if conn:
            conn.close()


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

    conn = None

    try:

        conn = get_connection()
        cursor = conn.cursor()

        user_id = session["user_id"]

        cursor.execute("""
            SELECT password_hash
            FROM Users
            WHERE user_id = ? AND role = 'student'
        """, (user_id,))

        user = cursor.fetchone()

        if user is None:

            return jsonify({
                "message": "Student not found"
            }), 404

        if not check_password_hash(
            user.password_hash,
            current_password
        ):

            return jsonify({
                "message": "Current password is incorrect"
            }), 401

        new_password_hash = generate_password_hash(
            new_password
        )

        cursor.execute("""
            UPDATE Users
            SET password_hash = ?
            WHERE user_id = ? AND role = 'student'
        """, (new_password_hash, user_id))

        conn.commit()

        return jsonify({
            "message": "Password changed successfully"
        }), 200

    except Exception as e:

        print("DATABASE ERROR:", repr(e))

        if conn:
            conn.rollback()

        return jsonify({
            "message": "Unable to change password"
        }), 500

    finally:

        if conn:
            conn.close()


from flask import Blueprint, render_template

students_bp = Blueprint("students", __name__)

# B.Tech semester selection page
@students_bp.route("/btech")
def btech():
    return render_template("btech.html")


# Semester 1
@students_bp.route("/student/semester-1")
def semester1():
    return render_template("student/semester 1.html")


# Semester 2
@students_bp.route("/student/semester-2")
def semester2():
    return render_template("student/semester 2.html")


# Semester 3
@students_bp.route("/student/semester-3")
def semester3():
    return render_template("student/semester 3.html")


# Semester 4
@students_bp.route("/student/semester-4")
def semester4():
    return render_template("student/semester 4.html")


# Semester 5
@students_bp.route("/student/semester-5")
def semester5():
    return render_template("student/semester 5.html")


# Semester 6
@students_bp.route("/student/semester-6")
def semester6():
    return render_template("student/semester 6.html")


# Semester 7
@students_bp.route("/student/semester-7")
def semester7():
    return render_template("student/semester 7.html")


# Semester 8
@students_bp.route("/student/semester-8")
def semester8():
    return render_template("student/semester 8.html")