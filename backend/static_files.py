from flask import Blueprint, current_app, send_from_directory
import os

static_bp = Blueprint("static_files", __name__)


@static_bp.route("/<path:filename>")
def serve_static_files(filename):

    templates_folder = os.path.join(
        current_app.root_path,
        "templates"
    )

    return send_from_directory(templates_folder, filename)