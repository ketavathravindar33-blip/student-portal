from flask import Blueprint, request, jsonify, session
from database import get_connection
from auth import login_required, admin_required

from decimal import Decimal, InvalidOperation
import pyodbc


progress_bp = Blueprint("progress", __name__)


# ADD STUDY PROGRESS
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

    if isinstance(hours, bool):
        return jsonify({"message": "Invalid study hours"}), 400

    try:
        study_hours = Decimal(str(hours))

        if not study_hours.is_finite() or study_hours < 0:
            raise ValueError

        if study_hours > Decimal("9999.99"):
            raise ValueError

        if study_hours.as_tuple().exponent < -2:
            raise ValueError

    except (InvalidOperation, ValueError, TypeError):
        return jsonify({
            "message": "Study hours must be between 0 and 9999.99, with at most 2 decimal places"
        }), 400

    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO StudyProgress
            (user_id, subject, topic, study_hours)
            OUTPUT INSERTED.progress_id
            VALUES (?, ?, ?, ?)
        """, (
            session["user_id"],
            subject,
            topic,
            study_hours
        ))

        progress_id = cursor.fetchone()[0]

        conn.commit()

        return jsonify({
            "message": "Study progress added successfully",
            "progress_id": progress_id
        }), 201

    except pyodbc.IntegrityError:

        if conn:
            conn.rollback()

        return jsonify({
            "message": "This topic already exists for this subject"
        }), 409

    except Exception as e:

        print("Study progress error:", e)

        if conn:
            conn.rollback()

        return jsonify({
            "message": "Unable to add study progress"
        }), 500

    finally:
        if conn:
            conn.close()


# VIEW ALL STUDY PROGRESS
@progress_bp.route("/api/student/progress", methods=["GET"])
@login_required
def view_study_progress():

    if session.get("role") != "admin":
        return jsonify({
            "message": "Admin access only"
        }), 403

    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                progress_id,
                user_id,
                subject,
                topic,
                study_hours,
                is_completed,
                created_at,
                updated_at
            FROM StudyProgress
            ORDER BY created_at DESC
        """)

        records = cursor.fetchall()

        progress_list = []

        for row in records:
            progress_list.append({
                "progress_id": row.progress_id,
                "user_id": row.user_id,
                "subject": row.subject,
                "topic": row.topic,
                "study_hours": float(row.study_hours),
                "is_completed": bool(row.is_completed),
                "created_at": str(row.created_at),
                "updated_at": str(row.updated_at)
            })

        return jsonify({
            "progress": progress_list
        }), 200

    except Exception as e:

        print("View progress error:", e)

        return jsonify({
            "message": "Unable to retrieve study progress"
        }), 500

    finally:
        if conn:
            conn.close()


# UPDATE STUDY PROGRESS
@progress_bp.route("/api/admin/progress/<int:progress_id>", methods=["PUT"])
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

    if isinstance(hours, bool):
        return jsonify({"message": "Invalid study hours"}), 400

    try:
        study_hours = Decimal(str(hours))

        if not study_hours.is_finite() or study_hours < 0:
            raise ValueError

        if study_hours > Decimal("9999.99"):
            raise ValueError

        if study_hours.as_tuple().exponent < -2:
            raise ValueError

    except (InvalidOperation, ValueError, TypeError):
        return jsonify({
            "message": "Invalid study hours"
        }), 400

    if not isinstance(completed, bool):
        return jsonify({
            "message": "is_completed must be true or false"
        }), 400

    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE StudyProgress
            SET
                subject = ?,
                topic = ?,
                study_hours = ?,
                is_completed = ?,
                updated_at = GETDATE()
            WHERE progress_id = ?
        """, (
            subject,
            topic,
            study_hours,
            completed,
            progress_id
        ))

        if cursor.rowcount == 0:
            return jsonify({
                "message": "Study progress not found"
            }), 404

        conn.commit()

        return jsonify({
            "message": "Study progress updated successfully"
        }), 200

    except pyodbc.IntegrityError:

        if conn:
            conn.rollback()

        return jsonify({
            "message": "This topic already exists for this subject"
        }), 409

    except Exception as e:

        print("Update progress error:", e)

        if conn:
            conn.rollback()

        return jsonify({
            "message": "Unable to update study progress"
        }), 500

    finally:
        if conn:
            conn.close()


# DELETE STUDY PROGRESS
@progress_bp.route("/api/admin/progress/<int:progress_id>", methods=["DELETE"])
@admin_required
def delete_study_progress(progress_id):

    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            DELETE FROM StudyProgress
            WHERE progress_id = ?
        """, (progress_id,))

        if cursor.rowcount == 0:
            return jsonify({
                "message": "Study progress not found"
            }), 404

        conn.commit()

        return jsonify({
            "message": "Study progress deleted successfully"
        }), 200

    except Exception as e:

        print("Delete progress error:", e)

        if conn:
            conn.rollback()

        return jsonify({
            "message": "Unable to delete study progress"
        }), 500

    finally:
        if conn:
            conn.close()


# STUDY PROGRESS STATISTICS
@progress_bp.route("/api/admin/progress/statistics", methods=["GET"])
@admin_required
def study_progress_statistics():

    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                COUNT(SP.progress_id) AS total_records,

                COALESCE(
                    SUM(SP.study_hours), 0
                ) AS total_study_hours,

                COALESCE(
                    SUM(CASE
                        WHEN SP.is_completed = 1 THEN 1
                        ELSE 0
                    END), 0
                ) AS completed_topics,

                COALESCE(
                    SUM(CASE
                        WHEN SP.is_completed = 0 THEN 1
                        ELSE 0
                    END), 0
                ) AS pending_topics,

                COUNT(DISTINCT CASE
                    WHEN U.role = 'student' THEN SP.user_id
                END) AS students_with_progress

            FROM StudyProgress SP

            INNER JOIN Users U
                ON SP.user_id = U.user_id
        """)

        row = cursor.fetchone()

        return jsonify({
            "total_records": row.total_records,
            "total_study_hours": float(row.total_study_hours),
            "completed_topics": row.completed_topics,
            "pending_topics": row.pending_topics,
            "students_with_progress": row.students_with_progress
        }), 200

    except Exception as e:

        print("Progress statistics error:", e)

        return jsonify({
            "message": "Unable to retrieve progress statistics"
        }), 500

    finally:
        if conn:
            conn.close()


# VIEW PROGRESS OF A PARTICULAR STUDENT
@progress_bp.route("/api/admin/progress/student/<int:user_id>", methods=["GET"])
@admin_required
def view_student_progress(user_id):

    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                progress_id,
                user_id,
                subject,
                topic,
                study_hours,
                is_completed,
                created_at,
                updated_at
            FROM StudyProgress
            WHERE user_id = ?
            ORDER BY created_at DESC
        """, (user_id,))

        records = cursor.fetchall()

        progress_list = []

        for row in records:
            progress_list.append({
                "progress_id": row.progress_id,
                "user_id": row.user_id,
                "subject": row.subject,
                "topic": row.topic,
                "study_hours": float(row.study_hours),
                "is_completed": bool(row.is_completed),
                "created_at": str(row.created_at),
                "updated_at": str(row.updated_at)
            })

        return jsonify({
            "user_id": user_id,
            "progress": progress_list
        }), 200

    except Exception as e:

        print("Student progress error:", e)

        return jsonify({
            "message": "Unable to retrieve student progress"
        }), 500

    finally:
        if conn:
            conn.close()