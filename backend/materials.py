from flask import Blueprint, request, jsonify, session
from database import get_connection
from auth import admin_required, login_required
from cloud_storage import upload_file, get_file_url
from werkzeug.utils import secure_filename


materials_bp = Blueprint("materials", __name__)


# -------------------------
# ALLOWED FILE
# -------------------------

def allowed_file(filename):

    return (
        "." in filename and
        filename.rsplit(".", 1)[1].lower() == "pdf"
    )


# -------------------------
# ADMIN UPLOAD MATERIAL
# -------------------------

@materials_bp.route("/api/admin/materials", methods=["POST"])
@admin_required
def upload_material():

    file = request.files.get("file")

    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()

    if not file:
        return jsonify({
            "message": "No file provided"
        }), 400

    if not title:
        return jsonify({
            "message": "Material title is required"
        }), 400

    if not file.filename:
        return jsonify({
            "message": "No file selected"
        }), 400

    if not allowed_file(file.filename):
        return jsonify({
            "message": "Only PDF files are allowed"
        }), 400

    original_filename = secure_filename(file.filename)

    conn = None

    try:

        file_path = upload_file(file, "notes")

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO StudyMaterials
            (title, description, filename, stored_filename, uploaded_by)
            VALUES (?, ?, ?, ?, ?)
        """, (
            title,
            description,
            original_filename,
            file_path,
            session["user_id"]
        ))

        conn.commit()

        return jsonify({
            "message": "Study material uploaded successfully!",
            "filename": original_filename,
            "cloud_path": file_path
        }), 201

    except Exception as e:

        print("UPLOAD ERROR:", repr(e))

        if conn:
            conn.rollback()

        return jsonify({
            "message": "Unable to upload study material"
        }), 500

    finally:

        if conn:
            conn.close()


# -------------------------
# STUDENT VIEW MATERIALS
# -------------------------

@materials_bp.route("/api/student/materials", methods=["GET"])
@login_required
def get_study_materials():

    if session.get("role") != "student":
        return jsonify({
            "message": "Student access only"
        }), 403

    conn = None

    try:

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                material_id,
                title,
                description,
                filename,
                stored_filename,
                uploaded_at
            FROM StudyMaterials
            ORDER BY uploaded_at DESC
        """)

        materials = cursor.fetchall()

        material_list = []

        for material in materials:

            cloud_path = material.stored_filename

            signed_url = get_file_url(cloud_path)

            material_list.append({

                "material_id": material.material_id,

                "title": material.title,

                "description": material.description,

                "filename": material.filename,

                "download_url": signed_url,

                "uploaded_at": str(material.uploaded_at)

            })

        return jsonify({
            "materials": material_list
        }), 200

    except Exception as e:

        print("MATERIAL RETRIEVAL ERROR:", repr(e))

        return jsonify({
            "message": "Unable to retrieve study materials"
        }), 500

    finally:

        if conn:
            conn.close()


# -------------------------
# ADMIN DELETE MATERIAL
# -------------------------

@materials_bp.route(
    "/api/admin/materials/<int:material_id>",
    methods=["DELETE"]
)
@admin_required
def delete_material(material_id):

    conn = None

    try:

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT stored_filename
            FROM StudyMaterials
            WHERE material_id = ?
        """, (material_id,))

        material = cursor.fetchone()

        if material is None:
            return jsonify({
                "message": "Study material not found"
            }), 404

        cursor.execute("""
            DELETE FROM StudyMaterials
            WHERE material_id = ?
        """, (material_id,))

        conn.commit()

        return jsonify({
            "message": "Study material deleted successfully"
        }), 200

    except Exception as e:

        print("DELETE ERROR:", repr(e))

        if conn:
            conn.rollback()

        return jsonify({
            "message": "Unable to delete study material"
        }), 500

    finally:

        if conn:
            conn.close()


# -------------------------
# ADMIN UPDATE MATERIAL
# -------------------------

@materials_bp.route(
    "/api/admin/materials/<int:material_id>",
    methods=["PUT"]
)
@admin_required
def update_material(material_id):

    data = request.get_json(silent=True) or {}

    title = data.get("title", "").strip()
    description = data.get("description", "").strip()

    if not title:
        return jsonify({
            "message": "Material title is required"
        }), 400

    conn = None

    try:

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT material_id
            FROM StudyMaterials
            WHERE material_id = ?
        """, (material_id,))

        material = cursor.fetchone()

        if material is None:
            return jsonify({
                "message": "Study material not found"
            }), 404

        cursor.execute("""
            UPDATE StudyMaterials
            SET title = ?, description = ?
            WHERE material_id = ?
        """, (title, description, material_id))

        conn.commit()

        return jsonify({
            "message": "Study material updated successfully"
        }), 200

    except Exception as e:

        print("UPDATE ERROR:", repr(e))

        if conn:
            conn.rollback()

        return jsonify({
            "message": "Unable to update study material"
        }), 500

    finally:

        if conn:
            conn.close()