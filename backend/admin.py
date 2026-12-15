from flask import (
    Blueprint,
    request,
    jsonify,
    session,
    render_template
)

from database import get_connection
from auth import admin_required


# =====================================
# ADMIN BLUEPRINT
# =====================================

admin_bp = Blueprint("admin", __name__)


# =====================================
# ADMIN DASHBOARD API
# =====================================

@admin_bp.route("/api/admin/dashboard", methods=["GET"])
@admin_required
def admin_dashboard():

    return jsonify({
        "message": "Welcome to Admin Dashboard",
        "username": session["username"]
    })


# =====================================
# ADMIN DASHBOARD PAGE
# =====================================

@admin_bp.route("/admin/dashboard", methods=["GET"])
@admin_required
def admin_dashboard_page():

    return render_template("admin_dashboard.html")


# =====================================
# VIEW ALL STUDENTS
# =====================================

@admin_bp.route("/api/admin/students", methods=["GET"])
@admin_required
def get_all_students():

    conn = None

    try:

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT user_id, username, email, role
            FROM Users
            WHERE role = 'student'
        """)

        students = cursor.fetchall()

        student_list = []

        for student in students:

            student_list.append({
                "user_id": student.user_id,
                "username": student.username,
                "email": student.email,
                "role": student.role
            })

        return jsonify({
            "students": student_list
        }), 200

    except Exception as e:

        print("DATABASE ERROR:", repr(e))

        return jsonify({
            "message": "Unable to retrieve students"
        }), 500

    finally:

        if conn:
            conn.close()


# =====================================
# VIEW ONE STUDENT
# =====================================

@admin_bp.route(
    "/api/admin/students/<int:user_id>",
    methods=["GET"]
)
@admin_required
def get_student(user_id):

    conn = None

    try:

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT user_id, username, email, role
            FROM Users
            WHERE user_id = ? AND role = 'student'
        """, (user_id,))

        student = cursor.fetchone()

        if student is None:

            return jsonify({
                "message": "Student not found"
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
            "message": "Unable to retrieve student"
        }), 500

    finally:

        if conn:
            conn.close()


# =====================================
# UPDATE STUDENT
# =====================================

@admin_bp.route(
    "/api/admin/students/<int:user_id>",
    methods=["PUT"]
)
@admin_required
def update_student(user_id):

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

        cursor.execute("""
            UPDATE Users
            SET username = ?, email = ?
            WHERE user_id = ? AND role = 'student'
        """, (username, email, user_id))

        if cursor.rowcount == 0:

            return jsonify({
                "message": "Student not found"
            }), 404

        conn.commit()

        return jsonify({
            "message": "Student updated successfully"
        }), 200

    except Exception as e:

        print("DATABASE ERROR:", repr(e))

        if conn:
            conn.rollback()

        return jsonify({
            "message": "Unable to update student"
        }), 500

    finally:

        if conn:
            conn.close()


# =====================================
# DELETE STUDENT
# =====================================

@admin_bp.route(
    "/api/admin/students/<int:user_id>",
    methods=["DELETE"]
)
@admin_required
def delete_student(user_id):

    conn = None

    try:

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            DELETE FROM Users
            WHERE user_id = ? AND role = 'student'
        """, (user_id,))

        if cursor.rowcount == 0:

            return jsonify({
                "message": "Student not found"
            }), 404

        conn.commit()

        return jsonify({
            "message": "Student deleted successfully"
        }), 200

    except Exception as e:

        print("DATABASE ERROR:", repr(e))

        if conn:
            conn.rollback()

        return jsonify({
            "message": "Unable to delete student"
        }), 500

    finally:

        if conn:
            conn.close()


# =====================================
# ADMIN STATISTICS
# =====================================

@admin_bp.route(
    "/api/admin/statistics",
    methods=["GET"]
)
@admin_required
def admin_statistics():

    conn = None

    try:

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT COUNT(*)
            FROM Users
            WHERE role = 'student'
        """)

        total_students = cursor.fetchone()[0]

        return jsonify({
            "total_students": total_students
        }), 200

    except Exception as e:

        print("DATABASE ERROR:", repr(e))

        return jsonify({
            "message": "Unable to retrieve statistics"
        }), 500

    finally:

        if conn:
            conn.close()