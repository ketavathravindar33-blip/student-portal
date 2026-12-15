from flask import Blueprint, request, jsonify, session

from database import get_supabase_client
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

    file_path = None

    try:

        supabase = get_supabase_client()

        # Upload PDF to Supabase Storage
        file_path = upload_file(file, "notes")

        # Save material details in Supabase database
        result = supabase.table("studymaterials").insert({
            "title": title,
            "description": description,
            "filename": original_filename,
            "stored_filename": file_path,
            "uploaded_by": session["user_id"]
        }).execute()

        return jsonify({
            "message": "Study material uploaded successfully!",
            "filename": original_filename,
            "cloud_path": file_path,
            "material_id": result.data[0]["material_id"]
        }), 201

    except Exception as e:

        print("UPLOAD ERROR:", repr(e))

        # If database insertion fails, remove uploaded file
        if file_path:
            try:
                supabase.storage.from_("notes").remove([file_path])
            except Exception as cleanup_error:
                print("STORAGE CLEANUP ERROR:", repr(cleanup_error))

        return jsonify({
            "message": "Unable to upload study material"
        }), 500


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

    try:

        supabase = get_supabase_client()

        result = (
            supabase.table("studymaterials")
            .select(
                "material_id, title, description, filename, stored_filename, uploaded_at"
            )
            .order("uploaded_at", desc=True)
            .execute()
        )

        material_list = []

        for material in result.data:

            cloud_path = material["stored_filename"]

            signed_url = get_file_url(cloud_path)

            material_list.append({
                "material_id": material["material_id"],
                "title": material["title"],
                "description": material["description"],
                "filename": material["filename"],
                "download_url": signed_url,
                "uploaded_at": str(material["uploaded_at"])
            })

        return jsonify({
            "materials": material_list
        }), 200

    except Exception as e:

        print("MATERIAL RETRIEVAL ERROR:", repr(e))

        return jsonify({
            "message": "Unable to retrieve study materials"
        }), 500


# -------------------------
# ADMIN DELETE MATERIAL
# -------------------------

@materials_bp.route(
    "/api/admin/materials/<int:material_id>",
    methods=["DELETE"]
)
@admin_required
def delete_material(material_id):

    try:

        supabase = get_supabase_client()

        # Find material
        result = (
            supabase.table("studymaterials")
            .select("material_id, stored_filename")
            .eq("material_id", material_id)
            .limit(1)
            .execute()
        )

        if not result.data:
            return jsonify({
                "message": "Study material not found"
            }), 404

        material = result.data[0]
        cloud_path = material["stored_filename"]

        # Delete database record first
        supabase.table("studymaterials") \
            .delete() \
            .eq("material_id", material_id) \
            .execute()

        # Delete PDF from Supabase Storage
        try:
            supabase.storage.from_("notes").remove([cloud_path])
        except Exception as storage_error:
            print("STORAGE DELETE ERROR:", repr(storage_error))

            return jsonify({
                "message": "Database record deleted, but cloud file deletion failed"
            }), 500

        return jsonify({
            "message": "Study material deleted successfully"
        }), 200

    except Exception as e:

        print("DELETE ERROR:", repr(e))

        return jsonify({
            "message": "Unable to delete study material"
        }), 500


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

    try:

        supabase = get_supabase_client()

        result = (
            supabase.table("studymaterials")
            .update({
                "title": title,
                "description": description
            })
            .eq("material_id", material_id)
            .select("material_id")
            .execute()
        )

        if not result.data:
            return jsonify({
                "message": "Study material not found"
            }), 404

        return jsonify({
            "message": "Study material updated successfully"
        }), 200

    except Exception as e:

        print("UPDATE ERROR:", repr(e))

        return jsonify({
            "message": "Unable to update study material"
        }), 500