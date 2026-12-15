from flask import (
    Blueprint,
    request,
    jsonify,
    session,
    render_template
)

from database import get_supabase_client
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

    try:

        supabase = get_supabase_client()

        result = (
            supabase.table("users")
            .select("user_id, username, email, role")
            .eq("role", "student")
            .execute()
        )

        return jsonify({
            "students": result.data
        }), 200

    except Exception as e:

        print("SUPABASE ERROR:", repr(e))

        return jsonify({
            "message": "Unable to retrieve students"
        }), 500


# =====================================
# VIEW ONE STUDENT
# =====================================

@admin_bp.route(
    "/api/admin/students/<int:user_id>",
    methods=["GET"]
)
@admin_required
def get_student(user_id):

    try:

        supabase = get_supabase_client()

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
                "message": "Student not found"
            }), 404

        return jsonify({
            "student": result.data[0]
        }), 200

    except Exception as e:

        print("SUPABASE ERROR:", repr(e))

        return jsonify({
            "message": "Unable to retrieve student"
        }), 500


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

    try:

        supabase = get_supabase_client()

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
                "message": "Student not found"
            }), 404

        return jsonify({
            "message": "Student updated successfully"
        }), 200

    except Exception as e:

        print("SUPABASE ERROR:", repr(e))

        return jsonify({
            "message": "Unable to update student. Check whether the email already exists."
        }), 500


# =====================================
# DELETE STUDENT
# =====================================

@admin_bp.route(
    "/api/admin/students/<int:user_id>",
    methods=["DELETE"]
)
@admin_required
def delete_student(user_id):

    try:

        supabase = get_supabase_client()

        result = (
            supabase.table("users")
            .delete()
            .eq("user_id", user_id)
            .eq("role", "student")
            .select("user_id")
            .execute()
        )

        if not result.data:

            return jsonify({
                "message": "Student not found"
            }), 404

        return jsonify({
            "message": "Student deleted successfully"
        }), 200

    except Exception as e:

        print("SUPABASE ERROR:", repr(e))

        return jsonify({
            "message": "Unable to delete student. Related study records may exist."
        }), 500


# =====================================
# ADMIN STATISTICS
# =====================================

@admin_bp.route(
    "/api/admin/statistics",
    methods=["GET"]
)
@admin_required
def admin_statistics():

    try:

        supabase = get_supabase_client()

        result = (
            supabase.table("users")
            .select("user_id", count="exact", head=True)
            .eq("role", "student")
            .execute()
        )

        total_students = result.count or 0

        return jsonify({
            "total_students": total_students
        }), 200

    except Exception as e:

        print("SUPABASE ERROR:", repr(e))

        return jsonify({
            "message": "Unable to retrieve statistics"
        }), 500