from flask import Blueprint, request, jsonify, session
from database import get_supabase_client
from auth import login_required, admin_required

from decimal import Decimal, InvalidOperation
from datetime import datetime, timezone


progress_bp = Blueprint("progress", __name__)


# =====================================
# HELPER: VALIDATE STUDY HOURS
# =====================================

def validate_study_hours(hours):

    if isinstance(hours, bool):
        raise ValueError

    value = Decimal(str(hours))

    if not value.is_finite() or value < 0:
        raise ValueError

    if value > Decimal("9999.99"):
        raise ValueError

    if value.as_tuple().exponent < -2:
        raise ValueError

    return value


# =====================================
# HELPER: FORMAT PROGRESS RECORD
# =====================================

def format_progress(row):

    return {
        "progress_id": row["progress_id"],
        "user_id": row["user_id"],
        "subject": row["subject"],
        "topic": row["topic"],
        "study_hours": float(row["study_hours"] or 0),
        "is_completed": bool(row["is_completed"]),
        "created_at": str(row["created_at"]),
        "updated_at": str(row["updated_at"])
    }


# =====================================
# ADD STUDY PROGRESS
# =====================================

@progress_bp.route("/api/student/progress", methods=["POST"])
@login_required
def add_study_progress():

    data = request.get_json(silent=True) or {}

    subject = data.get("subject", "").strip()
    topic = data.get("topic", "").strip()
    hours = data.get("study_hours", 0)

    if not subject or not topic:
        return jsonify({
            "message": "Subject and topic are required"
        }), 400

    try:
        study_hours = validate_study_hours(hours)

    except (InvalidOperation, ValueError, TypeError):
        return jsonify({
            "message": "Study hours must be between 0 and 9999.99, with at most 2 decimal places"
        }), 400

    try:

        supabase = get_supabase_client()

        result = supabase.table("studyprogress").insert({
            "user_id": session["user_id"],
            "subject": subject,
            "topic": topic,
            "study_hours": float(study_hours)
        }).execute()

        return jsonify({
            "message": "Study progress added successfully",
            "progress_id": result.data[0]["progress_id"]
        }), 201

    except Exception as e:

        print("Study progress error:", repr(e))

        if "23505" in str(e):
            return jsonify({
                "message": "This topic already exists for this subject"
            }), 409

        return jsonify({
            "message": "Unable to add study progress"
        }), 500


# =====================================
# VIEW ALL STUDY PROGRESS
# =====================================

@progress_bp.route("/api/student/progress", methods=["GET"])
@login_required
def view_study_progress():

    if session.get("role") != "admin":
        return jsonify({
            "message": "Admin access only"
        }), 403

    try:

        supabase = get_supabase_client()

        result = (
            supabase.table("studyprogress")
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )

        progress_list = [
            format_progress(row)
            for row in result.data
        ]

        return jsonify({
            "progress": progress_list
        }), 200

    except Exception as e:

        print("View progress error:", repr(e))

        return jsonify({
            "message": "Unable to retrieve study progress"
        }), 500


# =====================================
# UPDATE STUDY PROGRESS
# =====================================

@progress_bp.route(
    "/api/admin/progress/<int:progress_id>",
    methods=["PUT"]
)
@admin_required
def update_study_progress(progress_id):

    data = request.get_json(silent=True) or {}

    subject = data.get("subject", "").strip()
    topic = data.get("topic", "").strip()
    hours = data.get("study_hours")
    completed = data.get("is_completed")

    if not subject or not topic:
        return jsonify({
            "message": "Subject and topic are required"
        }), 400

    try:
        study_hours = validate_study_hours(hours)

    except (InvalidOperation, ValueError, TypeError):
        return jsonify({
            "message": "Invalid study hours"
        }), 400

    if not isinstance(completed, bool):
        return jsonify({
            "message": "is_completed must be true or false"
        }), 400

    try:

        supabase = get_supabase_client()

        result = (
            supabase.table("studyprogress")
            .update({
                "subject": subject,
                "topic": topic,
                "study_hours": float(study_hours),
                "is_completed": completed,
                "updated_at": datetime.now(timezone.utc).isoformat()
            })
            .eq("progress_id", progress_id)
            .select("progress_id")
            .execute()
        )

        if not result.data:
            return jsonify({
                "message": "Study progress not found"
            }), 404

        return jsonify({
            "message": "Study progress updated successfully"
        }), 200

    except Exception as e:

        print("Update progress error:", repr(e))

        if "23505" in str(e):
            return jsonify({
                "message": "This topic already exists for this subject"
            }), 409

        return jsonify({
            "message": "Unable to update study progress"
        }), 500


# =====================================
# DELETE STUDY PROGRESS
# =====================================

@progress_bp.route(
    "/api/admin/progress/<int:progress_id>",
    methods=["DELETE"]
)
@admin_required
def delete_study_progress(progress_id):

    try:

        supabase = get_supabase_client()

        result = (
            supabase.table("studyprogress")
            .delete()
            .eq("progress_id", progress_id)
            .select("progress_id")
            .execute()
        )

        if not result.data:
            return jsonify({
                "message": "Study progress not found"
            }), 404

        return jsonify({
            "message": "Study progress deleted successfully"
        }), 200

    except Exception as e:

        print("Delete progress error:", repr(e))

        return jsonify({
            "message": "Unable to delete study progress"
        }), 500


# =====================================
# STUDY PROGRESS STATISTICS
# =====================================

@progress_bp.route(
    "/api/admin/progress/statistics",
    methods=["GET"]
)
@admin_required
def study_progress_statistics():

    try:

        supabase = get_supabase_client()

        progress_result = (
            supabase.table("studyprogress")
            .select("progress_id, user_id, study_hours, is_completed")
            .execute()
        )

        student_result = (
            supabase.table("users")
            .select("user_id")
            .eq("role", "student")
            .execute()
        )

        records = progress_result.data

        total_records = len(records)

        total_study_hours = sum(
            float(row["study_hours"] or 0)
            for row in records
        )

        completed_topics = sum(
            1 for row in records
            if row["is_completed"]
        )

        pending_topics = total_records - completed_topics

        student_ids = {
            row["user_id"]
            for row in student_result.data
        }

        students_with_progress = len({
            row["user_id"]
            for row in records
            if row["user_id"] in student_ids
        })

        return jsonify({
            "total_records": total_records,
            "total_study_hours": total_study_hours,
            "completed_topics": completed_topics,
            "pending_topics": pending_topics,
            "students_with_progress": students_with_progress
        }), 200

    except Exception as e:

        print("Progress statistics error:", repr(e))

        return jsonify({
            "message": "Unable to retrieve progress statistics"
        }), 500


# =====================================
# VIEW PROGRESS OF A PARTICULAR STUDENT
# =====================================

@progress_bp.route(
    "/api/admin/progress/student/<int:user_id>",
    methods=["GET"]
)
@admin_required
def view_student_progress(user_id):

    try:

        supabase = get_supabase_client()

        result = (
            supabase.table("studyprogress")
            .select("*")
            .eq("user_id", user_id)
            .order("created_at", desc=True)
            .execute()
        )

        progress_list = [
            format_progress(row)
            for row in result.data
        ]

        return jsonify({
            "user_id": user_id,
            "progress": progress_list
        }), 200

    except Exception as e:

        print("Student progress error:", repr(e))

        return jsonify({
            "message": "Unable to retrieve student progress"
        }), 500